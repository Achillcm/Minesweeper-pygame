from pathlib import Path
import pygame


class SoundManager:
    def __init__(self) -> None:
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.enabled = False
        self._init_mixer()
        self._load_default_sounds()

    def _init_mixer(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.enabled = True
        except pygame.error as exc:
            print(f"[sound] mixer init failed: {exc}")
            self.enabled = False

    def _load_default_sounds(self) -> None:
        self.load("click", Path("assets/sounds/click.wav"))
        self.load("flag", Path("assets/sounds/flag.wav"))
        self.load("explosion", Path("assets/sounds/explosion.wav"))

    def load(self, key: str, path: Path) -> None:
        if not self.enabled:
            return
        if not path.exists():
            print(f"[sound] file not found: {path}")
            return
        try:
            self.sounds[key] = pygame.mixer.Sound(str(path))
        except pygame.error as exc:
            print(f"[sound] failed to load {path}: {exc}")

    def play(self, key: str) -> None:
        if not self.enabled:
            return
        sound = self.sounds.get(key)
        if sound is None:
            print(f"[sound] missing sound key: {key}")
            return
        sound.play()

