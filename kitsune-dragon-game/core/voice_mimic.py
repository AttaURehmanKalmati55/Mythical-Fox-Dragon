import threading
import time

try:
    import numpy as np
    import sounddevice as sd
    from scipy.signal import resample

    AUDIO_DEPS_AVAILABLE = True
except ImportError:
    AUDIO_DEPS_AVAILABLE = False


class VoiceMimic:
    def __init__(self, sample_rate: int = 22050, duration: float = 3.0, pitch_factor: float = 1.35):
        self.sample_rate = sample_rate
        self.duration = duration
        self.pitch_factor = pitch_factor
        self.is_busy = False

    def is_available(self) -> bool:
        return AUDIO_DEPS_AVAILABLE

    def record_and_mimic(self, on_status=None, on_finish=None):
        if not AUDIO_DEPS_AVAILABLE:
            if on_status:
                on_status("Install sounddevice, numpy, scipy for Voice Mimic.")
            if on_finish:
                on_finish(False)
            return

        if self.is_busy:
            if on_status:
                on_status("Already listening/mimicking...")
            return

        def worker():
            self.is_busy = True
            try:
                if on_status:
                    on_status(f"Listening ({int(self.duration)}s)... Speak now!")

                recording = sd.rec(
                    int(self.duration * self.sample_rate),
                    samplerate=self.sample_rate,
                    channels=1,
                    dtype="float32",
                )
                sd.wait()

                if on_status:
                    on_status("Kitsune-Dragon is mimicking your voice...")

                audio = recording.flatten()
                pitched_len = max(1, int(len(audio) / self.pitch_factor))
                pitched = resample(audio, pitched_len)
                final_audio = resample(pitched, len(audio))

                peak = float(np.max(np.abs(final_audio))) if len(final_audio) > 0 else 0.0
                if peak > 0:
                    final_audio = np.clip(final_audio / peak * 0.85, -1.0, 1.0)

                sd.play(final_audio, samplerate=self.sample_rate)
                sd.wait()
                time.sleep(0.1)

                if on_status:
                    on_status("Mimic complete! (+10 Happiness)")
                if on_finish:
                    on_finish(True)
            except Exception as exc:
                if on_status:
                    on_status(f"Mic/Audio error: {exc}")
                if on_finish:
                    on_finish(False)
            finally:
                self.is_busy = False

        threading.Thread(target=worker, daemon=True).start()
      
