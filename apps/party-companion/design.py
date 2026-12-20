"""Party Companion's look: dark neon, one colour per game. Each function makes one kind of post."""
import base64, html
from pathlib import Path

T = Path(__file__).resolve().parent / "brand"
FONT_DIR = Path(__file__).resolve().parents[2] / "shared/fonts"
GAMES = {  # name: (colour, light tint, icon)
    "Truth or Dare": ("#FF1744", "#FF6B86", "flame"),
    "Never Have I Ever": ("#00BFA5", "#5CE6CF", "beer"),
    "Would You Rather": ("#651FFF", "#A98BFF", "scale"),
    "Heads Up": ("#F50057", "#FF6FA3", "smartphone"),
    "Pictionary": ("#2979FF", "#82B1FF", "pencil"),
    "Dumb Charades": ("#FF6D00", "#FFAB6B", "clapperboard"),
    "3 AM Questions": ("#651FFF", "#A98BFF", "moon"),
}
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
e = html.escape
def rgba(h, a): return f"rgba({int(h[1:3],16)},{int(h[3:5],16)},{int(h[5:7],16)},{a})"
def icon(name, size):
    s = (T / f"icons/{name}.svg").read_text()
    return s[s.index("<svg"):].replace('width="24"', f'width="{size}"').replace('height="24"', f'height="{size}"')
def card(c, inner, extra=""):
    return f'<div class="card" style="background:{rgba(c,.15)};box-shadow:0 0 0 2px {rgba(c,.8)},0 0 70px {rgba(c,.35)};{extra}">{inner}</div>'
def badge(c, name):
    return f'<div class="badge" style="background:{c};box-shadow:0 0 60px {rgba(c,.6)}">{icon(name,72)}</div>'
def title(game, sub):
    c, t, i = GAMES[game]
    return f'<div class="row" style="gap:40px">{badge(c,i)}<div><h1 style="font-size:84px">{e(game)}</h1><p style="font-size:40px;font-weight:600;color:{t};margin-top:10px">{e(sub)}</p></div></div>'
def page(tag, tint, body, foot):
    return f'<main><div class="row between"><div class="row" style="gap:16px"><img src="data:image/png;base64,{ICON}"><p style="font-size:28px;font-weight:700">Party Companion</p></div><p class="tag" style="color:{tint}">{e(tag)}</p></div><section>{body}</section><footer>{foot}</footer></main>'
CTA = '<p class="soft" style="text-align:right">More in Party Companion<br>Link in bio</p>'
def comment(text): return f'<div class="row" style="gap:14px">{icon("message-circle",40)}<p style="font-size:36px;font-weight:800">{e(text)}</p></div>'

def would_you_rather(d):
    def opt(k, text, c): return card(c, f'<b class="letter" style="background:{c}">{k}</b><p class="opt">{e(text)}</p>', "display:flex;align-items:center;gap:32px;padding:48px")
    body = ('<h1 style="font-size:76px;margin-bottom:40px">Would you rather…</h1>' + opt("A", d["a"], "#651FFF") +
            '<div class="row or"><i></i><b>OR</b><i></i></div>' + opt("B", d["b"], "#2979FF"))
    return [page("Would you rather", "#A98BFF", body, comment("Comment A or B") + CTA)]

def never_have_i_ever(d):
    c, t, _ = GAMES["Never Have I Ever"]
    body = title("Never Have I Ever", d.get("sub", "Confess it all.")) + '<div style="height:56px"></div>' + card(
        c, f'<p style="font-size:34px;font-weight:700;color:{t};margin-bottom:28px">Never have I ever…</p><p class="big">{e(d["text"])}</p>')
    return [page("Party game", t, body, comment("Guilty? Say so below") + CTA)]

def question(d):
    """One prompt from any game, e.g. Truth or Dare or 3 AM Questions."""
    c, t, _ = GAMES[d["game"]]
    body = title(d["game"], d["sub"]) + '<div style="height:56px"></div>' + card(c, f'<p class="big">{e(d["text"])}</p>')
    return [page(d.get("tag", "Party game"), t, body, comment(d.get("cta", "Answer below")) + CTA)]

def game_list(d):
    chips = "".join(f'<div class="badge small" style="background:{GAMES[g["game"]][0]};box-shadow:0 0 40px {rgba(GAMES[g["game"]][0],.6)}">{icon(GAMES[g["game"]][2],60)}</div>' for g in d["games"])
    out = [page(d["tag"], "#A98BFF", f'<h1 style="font-size:120px">{e(d["headline"])}</h1><p style="font-size:42px;line-height:1.4;font-weight:500;color:#C9C3E6;margin:36px 0 64px">{e(d["intro"])}</p><div class="row" style="gap:26px">{chips}</div>', '<p style="font-size:36px;font-weight:800">Swipe for the list →</p>')]
    for n, g in enumerate(d["games"], 1):
        c, t, _ = GAMES[g["game"]]
        body = title(g["game"], g["sub"]) + '<div style="height:56px"></div>' + card(c, f'<p class="big" style="font-size:52px">{e(g["how"])}</p>') + \
            f'<p style="font-size:38px;line-height:1.4;font-weight:500;color:#DDD8F2;margin-top:48px"><b style="color:{t}">House rule:</b> {e(g["rule"])}</p>'
        out.append(page(f'{n} of {len(d["games"])}', t, body, ""))
    out.append(page(d["tag"], "#A98BFF", f'<img src="data:image/png;base64,{ICON}" style="width:200px;height:200px;border-radius:46px;margin-bottom:56px"><h1 style="font-size:104px">{e(d["end"])}</h1><p style="font-size:42px;line-height:1.4;font-weight:500;color:#C9C3E6;margin-top:36px">{e(d["end_sub"])}</p>', '<p style="font-size:36px;font-weight:800">Save this for later</p><p class="soft">Link in bio</p>'))
    return out

TEMPLATES = {f.__name__: f for f in (would_you_rather, never_have_i_ever, question, game_list)}
ICON = b64(T / "icon.png")
FONTS = "".join(f"@font-face{{font-family:PJS;font-weight:{w};src:url(data:font/woff2;base64,{b64(FONT_DIR/f'{w}.woff2')})}}" for w in (500, 600, 700, 800))
CSS = FONTS + """*{box-sizing:border-box;margin:0}body{background:#080B14;color:#fff;font-family:PJS,'Noto Color Emoji',sans-serif}
main{width:1080px;height:1350px;padding:96px 96px 88px;display:flex;flex-direction:column;justify-content:space-between}
main>div img{width:56px;height:56px;border-radius:14px}.row{display:flex;align-items:center}.between,footer{display:flex;align-items:center;justify-content:space-between}
footer{min-height:72px}.tag{font-size:24px;font-weight:700;letter-spacing:.14em;text-transform:uppercase}h1{line-height:1.04;font-weight:800;letter-spacing:-.03em;text-wrap:balance}p{text-wrap:pretty}
.card{border-radius:44px;padding:56px}.letter{flex:none;width:88px;height:88px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:800}
.opt{font-size:58px;line-height:1.15;font-weight:700;letter-spacing:-.02em}.big{font-size:60px;line-height:1.18;font-weight:700;letter-spacing:-.02em}
.or{gap:20px;margin:28px 0}.or i{flex:1;height:2px;background:rgba(169,139,255,.4)}.or b{padding:8px 26px;border-radius:99px;box-shadow:inset 0 0 0 2px rgba(169,139,255,.7);font-size:28px;letter-spacing:.2em;color:#CDBBFF}
.badge{flex:none;width:148px;height:148px;border-radius:40px;display:flex;align-items:center;justify-content:center}.badge.small{width:132px;height:132px;border-radius:36px}.soft{font-size:26px;line-height:1.35;font-weight:500;color:#C9C3E6}"""
