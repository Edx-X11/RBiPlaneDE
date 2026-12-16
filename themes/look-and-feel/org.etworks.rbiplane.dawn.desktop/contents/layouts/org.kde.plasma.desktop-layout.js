// RBiPlaneDE desktop layout: one floating glass taskbar along the bottom.
// Plasma runs this when you tick "Use desktop layout from theme" while applying
// the Global Theme. Made by tools/build.py in https://github.com/Edx-X11/RBiPlaneDE (MIT).

var panel = new Panel;
panel.location = "bottom";
panel.height = 2 * Math.ceil(gridUnit * 2.5 / 2);
panel.floating = true;
panel.opacity = "translucent";

// Keep the taskbar to the width of a 21:9 screen on very wide monitors.
var geo = screenGeometry(panel.screen);
var maximumWidth = Math.ceil(geo.height * 21 / 9);
if (geo.width > maximumWidth) {
    panel.alignment = "center";
    panel.minimumLength = maximumWidth;
    panel.maximumLength = maximumWidth;
}

var start = panel.addWidget("org.kde.plasma.kickoff");
start.currentConfigGroup = ["General"];
start.writeConfig("icon", "rbiplane-start");

panel.addWidget("org.kde.plasma.icontasks");
panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");
panel.addWidget("org.kde.plasma.showdesktop");

var desktops = desktopsForActivity(currentActivity());
for (var i = 0; i < desktops.length; i++) {
    desktops[i].wallpaperPlugin = "org.kde.image";
}
