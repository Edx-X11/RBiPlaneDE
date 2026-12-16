# RBI OS

[RBI OS](https://github.com/Edx-X11/RBI-OS-) is E_DX's planned desktop operating system: CachyOS
and Arch underneath, with RBiPlaneDE as its desktop. RBiPlaneDE is its own project so it can be
used on any Plasma 6 system now, and RBI OS pulls it in as a package.

In RBI OS:

- the **Arch package** from each release installs RBiPlaneDE for every user
- the installer applies `rbiplane apply auto` for new users, with the RBiPlane taskbar
- **SDDM** and **Plymouth** use the RBiPlane login screen and boot splash
- **RB-Term** is the terminal, with the RBiPlane colours; RB-Files and RBI's apps use the
  icon names in [[Icons]]

None of RBI OS is built yet; see its roadmap.
