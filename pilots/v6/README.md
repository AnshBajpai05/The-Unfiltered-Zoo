# Unplugged V6 · talking cut (paused)

[Script draft](SCRIPT.md) · [Wordless V5](../v5/)

**Status, 14 Dec 2026:** Reels are paused for 10 days while the Reel model is rebuilt. The account posts pictures only (3 a day, see [automation/plan.json](../../automation/plan.json)).

The first voice attempt (Kokoro, with pitch-shifting and EQ) was rejected: flat delivery, robotic shifting, weak male voices. It is not used anywhere.

**Next voice approach:** Qwen3-TTS (Apache-2.0, runs offline on CPU).
1. **Design:** each character's voice is designed from the "Voice-generation prompt" already written in their Character Bible.
2. **Lock:** that voice is cloned so every later line uses the same one.
3. **Acting:** emotion comes from the line itself, with no pitch hacks.
4. **Reactions:** spoken in the same voice, replacing the synthetic mumbles.

The script waits for those voices to be approved by ear.
