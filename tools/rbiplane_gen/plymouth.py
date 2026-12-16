"""RBiPlane boot splash: a Plymouth script theme.

The pictures it uses (logo.png, dot.png, entry.png, bullet.png) are drawn by
tools/build.py --images, with the wallpapers.
"""
from .palette import rgb

PLYMOUTH = """[Plymouth Theme]
Name=RBiPlane
Description=Rose glass boot splash for RBiPlaneDE
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/rbiplane
ScriptFile=/usr/share/plymouth/themes/rbiplane/rbiplane.script
"""

SCRIPT = """# RBiPlane boot splash for Plymouth. Made by tools/build.py in
# https://github.com/Edx-X11/RBiPlaneDE (MIT).

Window.SetBackgroundTopColor(%(top)s);
Window.SetBackgroundBottomColor(%(bottom)s);

screen_w = Window.GetWidth();
screen_h = Window.GetHeight();

logo.image = Image("logo.png");
logo.sprite = Sprite(logo.image);
logo.x = Window.GetX() + screen_w / 2 - logo.image.GetWidth() / 2;
logo.y = Window.GetY() + screen_h / 2 - logo.image.GetHeight() / 2 - 40;
logo.sprite.SetPosition(logo.x, logo.y, 1);

# five dots under the logo, lit one after another
dot_image = Image("dot.png");
for (i = 0; i < 5; i++) {
    dots[i] = Sprite(dot_image);
    dots[i].SetX(Window.GetX() + screen_w / 2 - 2 * 22 + i * 22 - dot_image.GetWidth() / 2);
    dots[i].SetY(logo.y + logo.image.GetHeight() + 48);
    dots[i].SetZ(1);
    dots[i].SetOpacity(0.25);
}

frame = 0;
fun refresh() {
    frame++;
    lit = Math.Int(frame / 8) %% 5;
    for (i = 0; i < 5; i++) {
        if (i == lit)
            dots[i].SetOpacity(1);
        else
            dots[i].SetOpacity(0.25);
    }
}
Plymouth.SetRefreshFunction(refresh);

# ---- password prompt (an encrypted disk) ----
entry_image = Image("entry.png");
bullet_image = Image("bullet.png");
entry.sprite = Sprite(entry_image);
entry.x = Window.GetX() + screen_w / 2 - entry_image.GetWidth() / 2;
entry.y = logo.y + logo.image.GetHeight() + 30;
entry.sprite.SetPosition(entry.x, entry.y, 2);
entry.sprite.SetOpacity(0);
prompt.sprite = Sprite();
bullets = [];

fun hide_prompt() {
    entry.sprite.SetOpacity(0);
    prompt.sprite.SetOpacity(0);
    for (i = 0; bullets[i]; i++)
        bullets[i].SetOpacity(0);
    for (i = 0; i < 5; i++)
        dots[i].SetOpacity(0.25);
}

fun display_normal() {
    hide_prompt();
}

fun display_password(text, count) {
    for (i = 0; i < 5; i++)
        dots[i].SetOpacity(0);
    entry.sprite.SetOpacity(1);
    prompt.image = Image.Text(text, %(text_rgb)s, 1, "Sans 12");
    prompt.sprite.SetImage(prompt.image);
    prompt.sprite.SetPosition(Window.GetX() + screen_w / 2 - prompt.image.GetWidth() / 2, entry.y - prompt.image.GetHeight() - 10, 2);
    prompt.sprite.SetOpacity(1);
    for (i = 0; bullets[i]; i++)
        bullets[i].SetOpacity(0);
    shown = count;
    if (shown > 20)
        shown = 20;
    for (i = 0; i < shown; i++) {
        bullets[i] = Sprite(bullet_image);
        bullets[i].SetPosition(entry.x + 18 + i * (bullet_image.GetWidth() + 6), entry.y + entry_image.GetHeight() / 2 - bullet_image.GetHeight() / 2, 3);
        bullets[i].SetOpacity(1);
    }
}

Plymouth.SetDisplayNormalFunction(display_normal);
Plymouth.SetDisplayPasswordFunction(display_password);

# ---- messages from the system ----
message.sprite = Sprite();
fun show_message(text) {
    message.image = Image.Text(text, %(faint_rgb)s, 1, "Sans 10");
    message.sprite.SetImage(message.image);
    message.sprite.SetPosition(Window.GetX() + screen_w / 2 - message.image.GetWidth() / 2, Window.GetY() + screen_h - 60, 2);
}
Plymouth.SetMessageFunction(show_message);

fun quit() {
    hide_prompt();
}
Plymouth.SetQuitFunction(quit);
"""


def _floats(hex_):
    return ", ".join("%.3f" % (v / 255) for v in rgb(hex_))


def files(p, version):
    c = p.c
    return {
        "plymouth/rbiplane/rbiplane.plymouth": PLYMOUTH,
        "plymouth/rbiplane/rbiplane.script": SCRIPT % {
            "top": _floats(c["frame"]), "bottom": _floats(c["surface"]),
            "text_rgb": _floats(c["text"]), "faint_rgb": _floats(c["textFaint"])},
    }
