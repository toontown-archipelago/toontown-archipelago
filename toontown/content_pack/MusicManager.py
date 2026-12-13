from toontown.toonbase import ToontownGlobals
from panda3d.core import AudioSound, DecalEffect, VirtualFileSystem, Filename
from direct.interval.IntervalGlobal import *
from toontown.content_pack import MusicRandomizerSongDisplay
import json
import random

class MusicManager:

    def __init__(self):
        fileSystem = VirtualFileSystem.getGlobalPtr()
        self.musicJson = json.loads(fileSystem.readFile(ToontownGlobals.musicJsonFilePath, True))
        self.musicJsonCopy = json.loads(fileSystem.readFile(ToontownGlobals.musicJsonFilePath, True))
        self.previousMusic = None
        self.songDisplay = MusicRandomizerSongDisplay.MusicRandomizerSongDisplay()
        self.songDisplay.set_default_options()
        self.currentMusic = {}
        self.currentMusicInfo = {}
        self.randomMusicInfo = {}
        self.storedMusicInfo = {}
        self.lastPlayedTrack = {}
        self.shuffledMusic = {}
        self._loadMusicPacks()
    
    def playMusic(self, json_code, looping=True, volume=1.0, interrupt=True, time=0.0, refresh=False, randomToggle=False):
        import builtins
        base = getattr(builtins, 'base', None)
        if self.previousMusic == json_code and not randomToggle and not refresh:
            curSound = self.currentMusic.get(json_code)
            curInfo = self.currentMusicInfo.get(json_code, {})
            if curSound is not None and curSound.status() == AudioSound.PLAYING and bool(curInfo.get("looping")) == bool(looping):
                return
        possible_paths = self.musicJson.get('global_music', {}).get(json_code, [])
        # Don't stop when music paths being called are the same AND rando isn't on
        # Checking for self.currentMusic will catch cases where the music is force stopped anyway (entering tunnels), to just start the track anyways
        if self.storedMusicInfo and self.currentMusic and not refresh:
            storedKey = list(self.storedMusicInfo.keys())[0]
            storedEntry = self.storedMusicInfo.get(storedKey, {})
            curSound = self.currentMusic.get(storedKey)
            if (
                storedEntry.get("path", []) == possible_paths
                and not getattr(base, 'randomMusic', False)
                and curSound is not None
                and curSound.status() == AudioSound.PLAYING
                and bool(storedEntry.get("looping")) == bool(looping)
            ):
                return
        self.storedMusicInfo = {
            json_code: {"looping": looping, "volume": volume, "interrupt": interrupt, "time": time, "path": possible_paths}
        }
        if self.currentMusic and interrupt:
            self.stopMusic()
        self.previousMusic = json_code
        if getattr(base, 'randomMusic', False):
            is_wild = False
            if getattr(base, 'localAvatar', None) and base.localAvatar.hasConnected():
                rng_option = base.localAvatar.slotData.get('seed_generation_type', 0)
                if rng_option in (3, 'wild'):
                    is_wild = True
            if is_wild:
                pool = self._getTrackPool()
                allowed_tracks = [t for t in pool if t != self.lastPlayedTrack.get(json_code)]
                if not allowed_tracks:
                    allowed_tracks = pool
                json_code_path = random.choice(allowed_tracks)
                self.lastPlayedTrack[json_code] = json_code_path
            else:
                if not getattr(self, 'shuffledMusic', {}):
                    self.setRandomizedMusic()
                if json_code in self.shuffledMusic:
                    json_code_path = self.shuffledMusic[json_code]
                else:
                    pool = self._getTrackPool()
                    if pool:
                        json_code_path = random.choice(pool)
                    elif possible_paths:
                        json_code_path = random.choice(possible_paths)
                    else:
                        return
        else:
            if possible_paths:
                json_code_path = random.choice(possible_paths)
            else:
                return
        sound = base.loader.loadMusic(json_code_path)
        if not sound:
            return
        self.currentMusic[json_code] = sound
        sound.setLoop(bool(looping))
        sound.setVolume(volume)
        sound.setTime(time)
        self.currentMusicInfo[json_code] = {"looping": bool(looping), "volume": volume, "interrupt": interrupt, "time": time, "path": [json_code_path]}
        base.playMusic(sound, looping=bool(looping), interrupt=interrupt, volume=volume, time=time)
        if getattr(base, 'randomMusic', False):
            track_name = self._getTrackName(json_code_path)
            if getattr(base, 'localAvatar', None):
                self.songDisplay.display_song(song_title="Now Playing: " + str(track_name))
                #from libotp.nametag.WhisperGlobals import WhisperType
                #base.localAvatar.setSystemMessage(0, "Now Playing: " + track_name, whisperType=WhisperType.WTMusicPack)

    def _loadMusicPacks(self):
        import os
        packs_dir = "resources/music_packs"
        if not os.path.exists(packs_dir):
            try:
                print("Making directory at " + packs_dir)
                os.makedirs(packs_dir)
            except Exception:
                pass
            return
        try:
            for root, folders, files in os.walk(packs_dir):
                for f in files:
                    if f.lower().endswith(".json"):
                        json_path = Filename(os.path.join(root, f).replace("\\", "/"))
                        fileSystem = VirtualFileSystem.getGlobalPtr()
                        pack_data = json.loads(fileSystem.readFile(json_path, True))
                        for key in list(pack_data.keys()):
                            if key in list(self.musicJson.get("global_music", {}).keys()):
                                # If we hit this, that means we've already replaced this key from a previous music pack, add to the list instead to randomize which pack music comes from
                                if self.musicJson["global_music"][key] != self.musicJsonCopy.get("global_music", {})[key]:
                                    self.musicJson.get("global_music", {})[key].extend(pack_data[key])
                                else:
                                    self.musicJson.get("global_music", {})[key] = pack_data[key]
        except Exception as e:
            print(e)

    def _getTrackPool(self):
        import builtins
        base = getattr(builtins, 'base', None)
        in_game_paths = []
        for paths in self.musicJson.get('global_music', {}).values():
            for p in paths:
                if p not in in_game_paths:
                    in_game_paths.append(p)
        import os
        custom_paths = []
        custom_dir = "resources/music_packs"
        if os.path.exists(custom_dir):
            try:
                for root, folders, files in os.walk(custom_dir):
                    for f in files:
                        if f.lower().endswith((".ogg", ".mp3", ".wav", ".flac", ".wma", ".aac", ".m4a", ".opus")):
                            custom_paths.append(os.path.join(root, f).replace("\\", "/"))
            except Exception:
                pass
        style = getattr(base, 'randomMusicStyle', 'Mix')
        if style == 'Custom Only':
            if custom_paths:
                return custom_paths
            return in_game_paths
        elif style == 'Mix':
            return custom_paths + in_game_paths
        else:
            return in_game_paths

    def _getTrackName(self, track_path):
        title = self._getAudioTitle(track_path)
        if title:
            return title
        import os
        filename = os.path.basename(track_path)
        name_without_ext = os.path.splitext(filename)[0]
        return name_without_ext.replace('_', ' ').replace('-', ' ').strip().title()

    def _getAudioTitle(self, file_path):
        import os
        ext = os.path.splitext(file_path)[1].lower()
        if ext in ('.ogg', '.flac'):
            return self._getOggTitle(file_path)
        elif ext == '.mp3':
            return self._getMp3Title(file_path)
        return None

    def _getMp3Title(self, file_path):
        try:
            with open(file_path, 'rb') as f:
                data = f.read(16384)
            idx = data.find(b'TIT2')
            if idx != -1:
                if len(data) >= idx + 11:
                    size_bytes = data[idx+4:idx+8]
                    frame_size = int.from_bytes(size_bytes, byteorder='big')
                    if 0 < frame_size < 1024:
                        encoding = data[idx+10]
                        raw_bytes = data[idx+11 : idx+11+frame_size-1]
                        if encoding == 0:
                            title = raw_bytes.decode('iso-8859-1', errors='ignore')
                        elif encoding == 1:
                            title = raw_bytes.decode('utf-16', errors='ignore')
                        elif encoding == 2:
                            title = raw_bytes.decode('utf-16-be', errors='ignore')
                        elif encoding == 3:
                            title = raw_bytes.decode('utf-8', errors='ignore')
                        else:
                            title = raw_bytes.decode('utf-8', errors='ignore')
                        title = title.replace('\x00', '').strip()
                        if title:
                            return title
            with open(file_path, 'rb') as f:
                f.seek(0, 2)
                file_size = f.tell()
                if file_size >= 128:
                    f.seek(-128, 2)
                    tag = f.read(3)
                    if tag == b'TAG':
                        title_bytes = f.read(30)
                        title = title_bytes.decode('iso-8859-1', errors='ignore').replace('\x00', '').strip()
                        if title:
                            return title
        except Exception:
            pass
        return None

    def _getOggTitle(self, file_path):
        try:
            with open(file_path, 'rb') as f:
                data = f.read(16384)
            idx = data.lower().find(b'title=')
            if idx != -1:
                start = idx + 6
                title_bytes = bytearray()
                for i in range(start, min(start + 128, len(data))):
                    b = data[i]
                    if 32 <= b <= 126 or b >= 128:
                        title_bytes.append(b)
                    else:
                        break
                title_str = title_bytes.decode('utf-8', errors='ignore').strip()
                if title_str:
                    return title_str
        except Exception:
            pass
        return None

    # Used when we are disabling music randomizer
    def getNormalMusicInfo(self):
        if self.storedMusicInfo:
            return self.storedMusicInfo
        return None

    def setRandomizedMusic(self):
        import builtins
        base = getattr(builtins, 'base', None)
        self.lastPlayedTrack = {}
        self.shuffledMusic = {}
        is_wild = False
        seed = None
        if getattr(base, 'localAvatar', None) and base.localAvatar.hasConnected():
            rng_option = base.localAvatar.slotData.get('seed_generation_type', 0)
            if rng_option in (3, 'wild'):
                is_wild = True
            else:
                seed = base.localAvatar.getSeed()
        if is_wild:
            return
        pool = self._getTrackPool()
        if not pool:
            return
        rng = random.Random()
        if seed is not None:
            rng.seed(seed)
        keys = sorted(list(self.musicJson.get('global_music', {}).keys()))
        pool_copy = sorted(list(pool))
        rng.shuffle(pool_copy)
        for i, key in enumerate(keys):
            self.shuffledMusic[key] = pool_copy[i % len(pool_copy)]

    def stopMusic(self):        
        for music in list(self.currentMusic.keys()):
            self.currentMusic[music].stop()
        self.currentMusic = {}
        self.currentMusicInfo = {}
        self.previousMusic = None

    def stopSpecificMusic(self, json_code):
        if json_code in list(self.currentMusic.keys()):
            self.currentMusic[json_code].stop()
            # using pop just incase we try to stop a specific music that isn't in the dict
            self.currentMusic.pop(json_code, None)
            self.currentMusicInfo.pop(json_code, None)
        if self.previousMusic == json_code:
            self.previousMusic = None

    def setVolume(self, volume=1.0):
        for music in list(self.currentMusic.keys()):
            self.currentMusic[music].setVolume(volume)
            self.currentMusicInfo[music]["volume"] = volume

    def setSpecificVolume(self, json_code, volume=1.0):
        if json_code in list(self.currentMusic.keys()):
            self.currentMusic[json_code].setVolume(volume)
            self.currentMusicInfo[json_code]["volume"] = volume

    def getTime(self, json_code):
        # We need to update the current time for this music
        self.updateTime(json_code)
        return self.currentMusicInfo[json_code]["time"]

    def updateTime(self, json_code):
        self.currentMusicInfo[json_code]["time"] = self.currentMusic[json_code].getTime()
        
    def getCurMusic(self):
        return self.currentMusic
    
    def getCurMusicInfo(self):
        # We need to update the current times for all music
        for code in list(self.currentMusicInfo.keys()):
            self.updateTime(code)
        return self.currentMusicInfo
    
    def setLoop(self, value):
        """
        Set the looping value for all current music tracks.
        
        :param value: The value to set.
        """
        for music in list(self.currentMusic.keys()):
            self.currentMusic[music].setLoop(value)
            self.currentMusicInfo[music]["looping"] = value
    
    def setSpecificLoop(self, json_code, value):
        """
        Set the looping value for a specific music track.
        
        :param json_code: The json code for the music track.
        :param value: The value to set.
        """
        if json_code in list(self.currentMusic.keys()):
            self.currentMusic[json_code].setLoop(value)
            self.currentMusicInfo[json_code]["looping"] = value            
            
    def getVolume(self):
        """
        Retrieve the volume of the current music track.
        """
        return self.currentMusic[list(self.currentMusic.keys())[0]].getVolume()
    
    def getSpecifcVolume(self, json_code):
        """
        Get the volume of a specific music track.
        
        :param json_code: The json code for the music track.
        """
        if json_code in list(self.currentMusic.keys()):
            return self.currentMusic[json_code].getVolume()
        return None
    
    def getSpecifcPlayRate(self, json_code):
        """
        Get the play rate of a specific music track.
        
        :param json_code: The json code for the music track.
        """
        if json_code in list(self.currentMusic.keys()):
            return self.currentMusic[json_code].getPlayRate()
        return None
            
    def setSpecifcPlayRate(self, json_code, rate):
        """
        Set the play rate of a specific music track.
        """
        if json_code in list(self.currentMusic.keys()):
            self.currentMusic[json_code].setPlayRate(rate)
            self.currentMusicInfo[json_code]["rate"] = rate
    
    def setPlayRate(self, rate):
        """
        Set the play rate of the current music.
        """
        for music in list(self.currentMusic.keys()):
            self.currentMusic[music].setPlayRate(rate)
            self.currentMusicInfo[music]["rate"] = rate

    def lerpPlayRate(self, json_key, to_data, duration):
        self.currentMusicInfo[json_key]["rate"] = to_data
        return LerpFunctionInterval(self.currentMusic[json_key].setPlayRate, fromData=self.getSpecifcPlayRate(json_key), toData=to_data, duration=duration)

    def lerpVolume(self, json_key, to_data, duration):
        self.currentMusicInfo[json_key]["volume"] = to_data
        return LerpFunctionInterval(self.currentMusic[json_key].setVolume, fromData=self.getVolume(), toData=to_data, duration=duration)