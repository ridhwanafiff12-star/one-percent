# Video source

One folder per video. Set up once:

```
cd video-src
npm install                                      # three.js and fonts
python3 -m venv .venv                            # Python 3.13
.venv/bin/pip install -r requirements.txt
source .venv/bin/activate                        # in each new terminal
```

On Windows use `.venv\Scripts\pip` and `.venv\Scripts\activate`.

Also needed: ffmpeg, and Playwright with Chromium for rendering.
`requirements-blender.txt` is only for `little_stupid` and `little_stupid_cyber`. `my_voice` needs extra packages that are not listed here.
