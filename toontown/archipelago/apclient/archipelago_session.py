# Represents a gameplay session attached to toon players, handles rewarding and sending items through the multiworld
import math
import os
from typing import List, TYPE_CHECKING, Any, Union

from toontown.archipelago.apclient.ap_client_enums import APClientEnums
from toontown.archipelago.apclient.archipelago_client import ArchipelagoClient
from toontown.archipelago.definitions import util
from toontown.archipelago.definitions.death_reason import DeathReason
from toontown.archipelago.packets.serverbound.bounce_packet import BouncePacket
from toontown.archipelago.packets.serverbound.location_checks_packet import LocationChecksPacket
from toontown.archipelago.packets.serverbound.location_scouts_packet import LocationScoutsPacket
from toontown.archipelago.packets.serverbound.say_packet import SayPacket
from toontown.archipelago.packets.serverbound.status_update_packet import StatusUpdatePacket
from toontown.archipelago.packets.serverbound.connect_update_packet import ConnectUpdatePacket
from toontown.archipelago.packets.serverbound.connect_packet import ConnectPacket
from toontown.archipelago.packets.serverbound.set_packet import SetPacket, DataStorageOperation
from toontown.archipelago.packets.serverbound.get_packet import GetPacket
from toontown.archipelago.packets.serverbound.set_notify_packet import SetNotifyPacket
from toontown.archipelago.util import global_text_properties
from toontown.archipelago.util.HintContainer import HintContainer
from toontown.archipelago.util.net_utils import ClientStatus
from apworld.toontown.options import DeathLinkOption
from toontown.archipelago.util.global_text_properties import MinimalJsonMessagePart, get_raw_formatted_string

if TYPE_CHECKING:
    from toontown.toon.DistributedToonAI import DistributedToonAI


class ArchipelagoSession:

    def __init__(self, avatar: "DistributedToonAI"):
        self.avatar = avatar  # The avatar that owns this session, DistributedToonAI
        self.client = ArchipelagoClient(self.avatar, self.avatar.getName())  # The client responsible for socket communication
        self.hint_container: HintContainer = HintContainer(self.avatar.doId)

        # If we want to ignore the version popup or not.
        self.ignore_version_mismatch: bool = False
        self._last_server_url: str = None

        self.default_ip = os.getenv("ARCHIPELAGO_IP", "127.0.0.1")
        self.connect_tried = False

    def handle_connect(self, server_url: str = None):
        if server_url or not self.connect_tried:
            server_url = server_url or self.default_ip
            if self._last_server_url is not None and server_url != self._last_server_url:
                self.ignore_version_mismatch = False
            self._last_server_url = server_url
            self.avatar.b_setArchipelagoIP(server_url)
            self.client.set_connect_url(server_url)
            self.connect_tried = True
        try:
            # Only try to connect if we aren't already connected
            if not self.client.is_connected():
                self.client.connect()
        except Exception as e:
            self.avatar.d_setSystemMessage(0, f"{e}")

    def handle_disconnect(self, due_to_mismatch=False):
        if self.client.is_connected():
            self.avatar.d_setSystemMessage(0, "Disconnected from the Archipelago session.")
        if due_to_mismatch:
            self.avatar.d_sendArchipelagoMessage(get_raw_formatted_string([MinimalJsonMessagePart(f"DISCONNECTED: Version mismatch between game and apworld.", color='red')]))
            self.ignore_version_mismatch = True
        self.client.team = 999
        self.client.stop()

    def handle_slot(self, new_slot, from_gui=False):
        self.client.update_identification(new_slot)
        self.avatar.b_setSlotName(new_slot)
        if not from_gui:
            self.avatar.d_setSystemMessage(0, f"Updated slot name to {new_slot}")

    def handle_password(self, new_password, from_gui=False):
        self.client.update_identification(self.client.slot_name, new_password)
        if not from_gui:
            self.avatar.d_setSystemMessage(0, f"Updated password")

    def handle_deathlink(self, linktype):
        if not self.client.is_connected():
            self.avatar.d_setSystemMessage(0, "Not connected to an Archipelago session, try again later.")
            return
        validTypes = {"off": DeathLinkOption.option_off,
                      "drain": DeathLinkOption.option_drain,
                      "one": DeathLinkOption.option_one,
                      "full": DeathLinkOption.option_full}
        if linktype not in validTypes.keys():
            self.avatar.d_setSystemMessage(0, f"Not a valid deathlink type, valid options are: off, drain, one, full")
        else:
            if hasattr(self.avatar, 'slotData'):
                ring_link = self.avatar.slotData.get('ring_link', False)
                update_packet = ConnectUpdatePacket()
                tags = []
                if linktype != "off":
                    tags.append(ConnectPacket.TAG_DEATHLINK)
                if ring_link:
                    tags.append(ConnectPacket.TAG_RINGLINK)
                update_packet.tags = tags
                self.client.send_packet(update_packet)
                newSlotData = self.avatar.slotData
                newSlotData['death_link'] = validTypes[linktype]
                self.avatar.b_setSlotData(newSlotData)
                self.avatar.d_setSystemMessage(0, f"Set deathlink to {linktype}.")
            else:
                self.avatar.d_setSystemMessage(0, f"Slot data not available, try again later.")

    def handle_ringlink(self):
        if not self.client.is_connected():
            self.avatar.d_setSystemMessage(0, "Not connected to an Archipelago session, try again later.")
            return
        if hasattr(self.avatar, 'slotData'):
            death_link = self.avatar.slotData.get('death_link', DeathLinkOption.option_off)
            ring_link = self.avatar.slotData.get('ring_link', False)
            update_packet = ConnectUpdatePacket()
            tags = []
            if death_link != DeathLinkOption.option_off:
                tags.append(ConnectPacket.TAG_DEATHLINK)
            if not ring_link:
                tags.append(ConnectPacket.TAG_RINGLINK)
            update_packet.tags = tags
            self.client.send_packet(update_packet)
            newSlotData = self.avatar.slotData
            # Swap ringlink value
            newSlotData['ring_link'] = not ring_link
            self.avatar.b_setSlotData(newSlotData)
            self.avatar.d_setSystemMessage(0, f"Toggled ringlink.")
        else:
            self.avatar.d_setSystemMessage(0, f"Slot data not available, try again later.")

    # Called from DisToonAI when this toon sends a chat message
    def handle_chat(self, message: str):

        # Handle the case where they want to change their slot name
        if message.startswith('!slot'):
            return self.handle_slot(message.removeprefix('!slot').lstrip())

        # Handle the case where they want to input a password
        if message.startswith('!password'):
            return self.handle_password(message.removeprefix('!password').lstrip())

        # Handle the case where they are trying to connect
        if message.startswith('!connect'):
            # Attempt to extract an AP server URL and port
            ip = message.removeprefix('!connect').lstrip()
            if not ip:
                ip = None

            return self.handle_connect(server_url=ip)

        if message.startswith('!deathlink'):
            dlType = message.removeprefix('!deathlink').lstrip()
            if not type:
                dlType = None
            return self.handle_deathlink(linktype=dlType)

        if message.startswith('!ringlink'):
            return self.handle_ringlink()

        # Handle the case where they are trying to disconnect
        if message.startswith('!disconnect'):
            return self.handle_disconnect()

        # Below we are only gonna consider the case we have a valid connection
        if self.client.state in (APClientEnums.DISCONNECTED, APClientEnums.CONNECTING):
            return

        # Get a clean version of the message, if there is no useful content in this string skip it
        clean = message.strip()
        if len(clean) <= 0:
            return

        # Anything else just send as an archipelago message
        packet = SayPacket()
        packet.text = clean
        self.client.send_packet(packet)

    # Called right when we get connected to the server, makes sure our locations are synced in case we got stuff
    # while disconnected from AP
    def sync(self):
        self.complete_checks(self.avatar.getCheckedLocations())

    # Call to send a packet to AP that a location check was completed
    def complete_check(self, check: int):
        self.complete_checks([check])

    def complete_checks(self, checks: List[int]):
        if len(checks) == 0:
            return

        checks_packet = LocationChecksPacket()
        checks_packet.locations = list(checks)
        self.client.send_packet(checks_packet)

    def cleanup(self):
        self.client.stop()

    # Sends a status update to AP that we have completed our goal
    def victory(self):
        goal_complete_packet = StatusUpdatePacket()
        goal_complete_packet.status = ClientStatus.CLIENT_GOAL
        self.client.send_packet(goal_complete_packet)

    # Call to send a LocationScout packet to AP so we can receive information about items at specific locations
    def scout(self, locations: List[Union[str, int, Any]], hint_item=False, force_broadcast=False):

        locationIDs = []
        for location in locations:
            if isinstance(location, int):
                location_id = location
            else:
                location_id = util.ap_location_name_to_id(location)
            if location_id in self.client.all_locations:
                locationIDs.append(location_id)
            else:
                loc_name = location.value if hasattr(location, 'value') else str(location)
                self.avatar.d_setSystemMessage(0, f'DEBUG: {loc_name} is missing, this is likely a generation bug caused by another apworld.')
                self.avatar.d_setSystemMessage(0, 'DEBUG: Please inform your host to check the generation log for a warning.')

        scout_packet = LocationScoutsPacket()
        scout_packet.locations = locationIDs

        if hint_item and force_broadcast:
            scout_packet.create_as_hint = 2
        elif hint_item:
            scout_packet.create_as_hint = 1

        self.client.send_packet(scout_packet)

    # Called when the toon that owns this ap session dies. Mainly used for deathlink purposes
    def toon_died(self):

        # If deathlink is off don't do anything
        if self.avatar.slotData.get('death_link', DeathLinkOption.option_off) == DeathLinkOption.option_off:
            return

        # If our cause of death is a deathlink event from another player, don't continue
        if self.avatar.getDeathReason() == DeathReason.DEATHLINK:
            return

        # Create a deathlink packet
        deathlink_packet = BouncePacket()
        deathlink_packet.add_deathlink_data(self.avatar)
        self.client.send_packet(deathlink_packet)

        # Tell the person that they caused a death to happen
        death_component = self.avatar.getDeathReason().format(self.avatar)
        msg = global_text_properties.get_raw_formatted_string([
            MinimalJsonMessagePart("[DeathLink] ", color='red'),
            MinimalJsonMessagePart("Everyone died because "),
            MinimalJsonMessagePart(f"{death_component}", color='salmon')
        ])
        self.avatar.d_sendArchipelagoMessage(msg)

    def toon_change_money(self, amount, isLocalChange=True):

        # If ringlink is off don't do anything
        if not self.avatar.slotData.get('ring_link', False):
            return

        # We don't need to do ringlink packets if change is from another
        if not isLocalChange:
            return

        amount = int(math.ceil(amount/10))

        # Create a deathlink packet
        ringlink_packet = BouncePacket()
        ringlink_packet.add_ringlink_data(self.avatar, amount)
        self.client.send_packet(ringlink_packet)

    # Store data - optionally specific to this slot.
    def store_data(self, data: dict[str,Any], private=True):
        if private:
            data = {f"slot{str(self.client.slot)}:{k}":v for k,v in data.items()}
        packets = []
        for k,v in data.items():
            packet = SetPacket()
            packet.operations.append(DataStorageOperation(operation="replace", value=v))
            packet.key=k
            packets.append(packet)
        self.client.send_packets(packets)

    # Get data - optionally specific to this slot
    def get_data(self, keys: list[str], private=False):
        if private:
            keys = [f"slot{str(self.client.slot)}:{i}" for i in keys]
        packet = GetPacket()
        packet.keys = keys
        self.client.send_packet(packet)

    # Request to be sent the stored data if it changes.
    def subscribe_data(self, keys: list[str], private=False):
        if private:
            keys = [f"slot{str(self.client.slot)}:{i}" for i in keys]
        packet = SetNotifyPacket()
        packet.keys = keys
        self.client.send_packet(packet)

    # Apply multiple operations on stored archipelago data.
    # Most useful for syncing jellybeans and gag xp.
    def apply_ops_on_data(self, key: str, ops: list[tuple[str, Any]], private=False, *, default=0):
        packet = SetPacket()
        packet.key = key
        if private:
            packet.key = f"slot{str(self.client.slot)}:{key}"
        for op, value in ops:
            packet.operations.append(DataStorageOperation(operation=op, value=value))
        packet.default=default
        self.client.send_packet(packet)


    """
    Methods to retrieve information about an Archipelago Session
    """

    def getSlotId(self) -> int:
        return self.client.slot

    def getTeamId(self) -> int:
        return self.client.team

    """
    Methods to help with hint management
    """
    def getHintContainer(self) -> HintContainer:
        return self.hint_container
