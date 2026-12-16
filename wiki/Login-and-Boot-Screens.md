# Login and Boot Screens

These are installed for everyone, so they need `sudo`:

```sh
./install.sh --system                         # install them
./install.sh --system --set-login --set-boot  # install them and use them
```

## Login screen (SDDM)

A Qt 6 theme for SDDM 0.21 and newer: the wallpaper, a large clock, and a blurred glass card with
your picture (or your first letter), your user name, the password box and a *Sign in* button.
A wrong password shakes the card and says so; Caps Lock gets a warning. The session picker sits
bottom left and Sleep, Restart and Shut down bottom right.

`--set-login` writes `/etc/sddm.conf.d/rbiplane.conf` with `Current=rbiplane`. You can also pick it in
System Settings > Colours & Themes > Login Screen (SDDM). Change its picture or clock in
`/usr/share/sddm/themes/rbiplane/theme.conf`.

Try it without logging out:

```sh
sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/rbiplane
```

## Boot splash (Plymouth)

The RBiPlane mark on a night-rose gradient with five dots lighting in turn. If your disk is
encrypted, it asks for the password in a rose box. `--set-boot` runs `plymouth-set-default-theme
rbiplane`; then rebuild your initramfs so the next boot uses it:

```sh
sudo mkinitcpio -P                     # Arch, CachyOS
sudo dracut --regenerate-all --force   # Fedora and others
```

Plymouth must already be set up on your system (on Arch, the `plymouth` hook in
`/etc/mkinitcpio.conf` and `splash` on the kernel command line).
