from pathlib import Path
import re


ROOT = Path(__file__).parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
JS = (ROOT / "app.js").read_text(encoding="utf-8")
CSS = (ROOT / "styles.css").read_text(encoding="utf-8")


def test_html_references_local_files():
    assert 'href="styles.css"' in HTML
    assert 'src="app.js"' in HTML
    for relative_path in re.findall(r'(?:src|href)="([^"#?]+)"', HTML):
        if relative_path.startswith(("http://", "https://")):
            continue
        assert (ROOT / relative_path).exists(), relative_path


def test_required_controls_are_present_and_bound():
    control_ids = {
        "food-input",
        "add-foods",
        "clear-custom",
        "category-filter",
        "draw-food",
        "reroll-result",
        "accept-result",
        "skip-result",
        "like-result",
        "reset-round",
        "clear-history",
    }
    for control_id in control_ids:
        assert f'id="{control_id}"' in HTML
        assert f'querySelector("#{control_id}")' in JS


def test_food_icons_are_local_and_complete():
    icon_names = {
        "noodles", "rice", "dumpling", "burger", "fried-chicken", "hotpot",
        "barbecue", "porridge", "salad", "sandwich", "bubble-tea", "dessert",
        "fruit", "bowl",
    }
    assert all(f'"{name}"' in JS for name in icon_names - {"bowl"})
    missing = [name for name in icon_names if not (ROOT / "assets" / f"{name}.svg").exists()]
    assert not missing, f"missing icons: {missing}"


def test_core_behavior_strings_are_present():
    for marker in (
        "localStorage",
        "parseFoods",
        "candidateItems",
        "Math.random",
        "state.used",
        "state.history",
        "prefers-reduced-motion",
    ):
        haystack = JS if marker != "prefers-reduced-motion" else CSS
        assert marker in haystack


def test_like_state_is_persisted_and_toggle_is_bound():
    for marker in ("likes", "likedResults", "likeCount", "已赞", "已取消点赞", "收到你的点赞了"):
        assert marker in JS


def test_sensitive_text_is_escaped_before_inner_html():
    assert "function escapeHtml" in JS
    assert "escapeHtml(item.name)" in JS
    assert "escapeHtml(item.category)" in JS


def test_readme_describes_shareable_static_app():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for marker in ("静态网页", "GitHub Pages", "本地浏览器"):
        assert marker in readme

