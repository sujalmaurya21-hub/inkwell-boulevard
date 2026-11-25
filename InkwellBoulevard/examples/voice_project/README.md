# Voice project template
1. Copy this folder anywhere. Rename `voices.example.json` to `voices.json` and set your voice id
   (`tts_build.py search NARRATOR "energetic young narrator"` lists Voice Library candidates and downloads free previews).
2. Put YOUR OWN ElevenLabs key in `.env.local` here (copy `.env.example` from the kit root) or in `ELEVENLABS_API_KEY`.
   Never share that file.
3. From this folder: `<kit>\.venv\Scripts\python -I <kit>\code\voice\tts_build.py samples`, then `build`, then
   `vo_finish.py 1.12`, then `stt_check.py`. Output: `vo/vo.wav` and `vo/vo_words.json`.
