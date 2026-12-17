// Draws an Aurorae theme's frame with KSvg exactly as Aurorae does (the "decoration" frame, at a window's size plus
// the theme's padding), so the window shadow can be looked at without KWin in between. For tests. (MIT)
//   framedump decoration.svg out.png WIDTH HEIGHT
#include <KSvg/FrameSvg>
#include <QGuiApplication>
#include <QImage>
#include <QPainter>
#include <cstdio>

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc < 5) {
        std::fprintf(stderr, "usage: framedump decoration.svg out.png WIDTH HEIGHT\n");
        return 2;
    }
    KSvg::FrameSvg frame;
    frame.setImagePath(QString::fromLocal8Bit(argv[1]));
    frame.setElementPrefix(QStringLiteral("decoration"));
    frame.setEnabledBorders(KSvg::FrameSvg::AllBorders);
    const QSize size(atoi(argv[3]), atoi(argv[4]));
    frame.resizeFrame(size);
    std::printf("valid %d, margins L%.1f T%.1f R%.1f B%.1f, stretch %d\n", frame.isValid(),
                frame.fixedMarginSize(KSvg::FrameSvg::LeftMargin), frame.fixedMarginSize(KSvg::FrameSvg::TopMargin),
                frame.fixedMarginSize(KSvg::FrameSvg::RightMargin), frame.fixedMarginSize(KSvg::FrameSvg::BottomMargin),
                frame.hasElement(QStringLiteral("hint-stretch-borders")));
    for (const char *e : {"decoration-topleft", "decoration-top", "decoration-left", "decoration-center", "decoration-bottomleft"}) {
        const QSizeF s = frame.elementSize(QString::fromLatin1(e));
        std::printf("%s %.2fx%.2f\n", e, s.width(), s.height());
    }
    QImage img(size, QImage::Format_ARGB32_Premultiplied);
    img.fill(Qt::transparent);
    QPainter p(&img);
    frame.paintFrame(&p, QPointF(0, 0));
    p.end();
    // on white, so the shadow shows
    QImage out(size, QImage::Format_RGB32);
    out.fill(Qt::white);
    QPainter q(&out);
    q.drawImage(0, 0, img);
    q.end();
    return out.save(QString::fromLocal8Bit(argv[2])) ? 0 : 1;
}
