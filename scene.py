"""Push coupon assemblies to the OCP browser viewer.

Start the viewer once:

    uv run --extra view python -m ocp_vscode

Then push a scene:

    uv run --extra view python scene.py
    uv run --extra view python scene.py ball
"""

from bsb_flipup.scene import main

if __name__ == "__main__":
    main()
