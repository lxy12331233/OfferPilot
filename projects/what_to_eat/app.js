const STORAGE_KEY = "what-to-eat-state-v1";

const FOOD_ITEMS = [
  ["tomato-noodles", "番茄鸡蛋面", "面食", "noodles", "想吃热乎乎的主食时，它很稳。"],
  ["beef-noodles", "牛肉面", "面食", "noodles", "汤面一端上来，今天就有着落了。"],
  ["fried-noodles", "炒面", "面食", "noodles", "锅气和饱腹感都安排上。"],
  ["rice-bowl", "照烧鸡腿饭", "米饭", "rice", "一份有肉有饭的安心选择。"],
  ["curry-rice", "咖喱饭", "米饭", "rice", "浓郁咖喱负责把心情拌匀。"],
  ["fried-rice", "蛋炒饭", "米饭", "rice", "简单、快速、香气很足。"],
  ["dumplings", "饺子", "小吃", "dumpling", "圆滚滚的饺子，适合认真吃一顿。"],
  ["wontons", "馄饨", "小吃", "dumpling", "想吃点轻松的，就选一碗馄饨。"],
  ["burger", "汉堡", "快餐", "burger", "今天让面包和肉饼接管选择。"],
  ["fried-chicken", "炸鸡", "快餐", "fried-chicken", "酥脆一下，心情会变好。"],
  ["sandwich", "三明治", "快餐", "sandwich", "适合不想花太多时间吃饭的日子。"],
  ["hotpot", "火锅", "火锅烧烤", "hotpot", "把喜欢的食材都放进热气里。"],
  ["barbecue", "烧烤", "火锅烧烤", "barbecue", "今天的快乐可以带一点烟火气。"],
  ["mala-tang", "麻辣烫", "火锅烧烤", "hotpot", "自己挑食材，辣度也由你决定。"],
  ["porridge", "粥", "清淡", "porridge", "胃口想休息时，热粥很合适。"],
  ["salad", "鸡肉沙拉", "清淡", "salad", "清爽一点，也能吃得很满足。"],
  ["rice-noodle-roll", "肠粉", "小吃", "dumpling", "软糯的肠粉，适合换换口味。"],
  ["pancake", "煎饼", "小吃", "sandwich", "一张煎饼把今天的饥饿卷起来。"],
  ["bubble-tea", "奶茶", "饮品甜点", "bubble-tea", "把饮品当作今天的小奖励。"],
  ["cake", "蛋糕", "饮品甜点", "dessert", "今天值得留一块甜甜的空间。"],
  ["fruit", "水果拼盘", "饮品甜点", "fruit", "清清爽爽地结束今天的选择。"],
  ["ice-cream", "冰淇淋", "饮品甜点", "dessert", "天气和心情都允许的话，来点冰凉的。"],
  ["pork-rice", "卤肉饭", "米饭", "rice", "卤汁一浇，米饭立刻有了主角光环。"],
  ["claypot-rice", "煲仔饭", "米饭", "rice", "锅巴已经在向你发出邀请。"],
  ["roast-duck-rice", "烧鸭饭", "米饭", "rice", "脆皮和米饭今天达成合作。"],
  ["beef-rice", "牛肉饭", "米饭", "rice", "今天需要一份认真负责的饱腹感。"],
  ["rice-noodles", "过桥米线", "面食", "noodles", "汤底先到，配料随后，仪式感上线。"],
  ["luosifen", "螺蛳粉", "面食", "noodles", "闻起来很有态度，吃起来更有态度。"],
  ["cold-noodles", "冷面", "面食", "noodles", "清清凉凉，适合给脑子降个温。"],
  ["chongqing-noodles", "重庆小面", "面食", "noodles", "红油一拌，选择困难暂时退场。"],
  ["ramen", "日式拉面", "面食", "noodles", "今天也可以把自己安排进漫画里。"],
  ["xiaolongbao", "小笼包", "小吃", "dumpling", "小心烫，快乐很快就会冒出来。"],
  ["shengjian", "生煎包", "小吃", "dumpling", "底部脆脆的，心情也跟着脆亮。"],
  ["guotie", "锅贴", "小吃", "dumpling", "今天的锅气已经到位。"],
  ["jianbing", "鸡蛋灌饼", "小吃", "sandwich", "一张饼，装下今天的大部分心事。"],
  ["roujiamo", "肉夹馍", "小吃", "sandwich", "碳水和肉的握手项目。"],
  ["guan-dong-zhu", "关东煮", "小吃", "hotpot", "一个个挑，像在给晚餐做选秀。"],
  ["pizza", "披萨", "快餐", "sandwich", "芝士拉丝可以暂时解决很多问题。"],
  ["hotdog", "热狗", "快餐", "sandwich", "简单直接，今天不想开会。"],
  ["chicken-roll", "鸡肉卷", "快餐", "sandwich", "卷起来吃，烦恼也卷走一点。"],
  ["chicken-cutlet", "鸡排", "快餐", "fried-chicken", "外脆里嫩，属于很会鼓励人的食物。"],
  ["grilled-fish", "烤鱼", "火锅烧烤", "barbecue", "今天的鱼负责把饭桌气氛烤热。"],
  ["skewers", "烤串", "火锅烧烤", "barbecue", "一串不够，那就把选择权交给下一串。"],
  ["bibimbap", "石锅拌饭", "米饭", "rice", "拌一拌，今天的烦恼也许就均匀了。"],
  ["sushi", "寿司", "清淡", "rice", "小份多样，适合想每样都尝一点。"],
  ["poke", "牛油果拌饭", "清淡", "salad", "清爽但有内容，像一份靠谱的简历。"],
  ["sandwich-tuna", "金枪鱼三明治", "清淡", "sandwich", "不想吃太重，就让面包先出场。"],
  ["yogurt", "酸奶水果杯", "饮品甜点", "fruit", "轻轻松松给今天加一点甜。"],
  ["lemon-tea", "柠檬茶", "饮品甜点", "bubble-tea", "酸甜一下，脑子会重新开机。"],
  ["red-bean-cake", "红豆饼", "饮品甜点", "dessert", "小小一块，足够让下午变得有盼头。"],
  ["soy-milk", "豆浆油条", "小吃", "porridge", "早餐也可以在任何时间登场。"]
].map(([id, name, category, icon, tip]) => ({ id, name, category, icon, tip, source: "common" }));

const BANTER_LINES = [
  "这次是随机的，真的。",
  "你已经开始研究随机数了。",
  "要不我直接把菜单摊开给你？",
  "你其实在开始抽的时候就知道吃什么了。",
  "菜单没变，犹豫变长了。",
  "再抽下去，晚饭要变成夜宵了。",
  "小厨师建议，先吃饭，再思考人生。"
];

const state = loadState();

function loadState() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    return {
      source: saved.source || "common",
      category: saved.category || "全部",
      customFoods: Array.isArray(saved.customFoods) ? saved.customFoods : [],
      excluded: Array.isArray(saved.excluded) ? saved.excluded : [],
      used: Array.isArray(saved.used) ? saved.used : [],
      history: Array.isArray(saved.history) ? saved.history.slice(0, 8) : [],
      result: saved.result || null,
      drawCount: Number.isInteger(saved.drawCount) ? saved.drawCount : 0,
      likes: saved.likes && typeof saved.likes === "object" && !Array.isArray(saved.likes) ? saved.likes : {},
      likedResults: Array.isArray(saved.likedResults) ? saved.likedResults : []
    };
  } catch {
    return { source: "common", category: "全部", customFoods: [], excluded: [], used: [], history: [], result: null, drawCount: 0, likes: {}, likedResults: [] };
  }
}

function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function slugify(text) {
  return `custom-${Array.from(text).map(char => char.codePointAt(0).toString(16)).join("")}`;
}

function parseFoods(text) {
  return text.split(/[\n,，、;；]+/).map(item => item.trim()).filter(Boolean);
}

function customItems() {
  return state.customFoods.map(name => ({
    id: slugify(name), name, category: "我的选项", icon: "bowl", tip: "这是你亲自放进菜单的选择。", source: "custom"
  }));
}

function candidateItems() {
  let items = [];
  if (state.source === "common" || state.source === "mix") items = items.concat(FOOD_ITEMS);
  if (state.source === "custom" || state.source === "mix") items = items.concat(customItems());
  const filtered = state.category === "全部" ? items : items.filter(item => item.category === state.category);
  return filtered.filter(item => !state.excluded.includes(item.id));
}

function iconPath(item) { return `assets/${item.icon}.svg`; }
function getBanter(count) { return count > 0 ? BANTER_LINES[Math.min(count - 1, BANTER_LINES.length - 1)] : "先抽一次，看看今天的命运。"; }
function likeCount(item) { return item ? Number(state.likes[item.id]) || 0 : 0; }
function hasLiked(item) { return Boolean(item && state.likedResults.includes(item.id)); }

function renderMenuPreview() {
  const container = document.querySelector("#menu-preview");
  const items = candidateItems();
  document.querySelector("#pool-count").textContent = `候选 ${items.length} 个`;
  if (!items.length) {
    container.innerHTML = `<div class="empty-history">还没有候选项，先添加几个食物吧。</div>`;
    return;
  }
  container.innerHTML = items.map(item => `
    <div class="food-chip">
      <img src="${iconPath(item)}" alt="" />
      <span>${escapeHtml(item.name)}</span>
      <button class="chip-remove" data-remove="${item.id}" type="button" aria-label="移除 ${escapeHtml(item.name)}">×</button>
    </div>`).join("");
  container.querySelectorAll("[data-remove]").forEach(button => button.addEventListener("click", () => {
    const id = button.dataset.remove;
    if (id.startsWith("custom-")) state.customFoods = state.customFoods.filter(name => slugify(name) !== id);
    else state.excluded = [...new Set([...state.excluded, id])];
    state.used = state.used.filter(usedId => usedId !== id);
    saveState(); renderAll();
  }));
}

function renderHistory() {
  const container = document.querySelector("#history-list");
  if (!state.history.length) {
    container.innerHTML = `<div class="empty-history">今天还没有抽取记录。</div>`;
    return;
  }
  container.innerHTML = state.history.map(item => `
    <div class="history-item"><img src="${iconPath(item)}" alt="" /><div><strong>${escapeHtml(item.name)}</strong><small>${escapeHtml(item.category)}</small></div></div>`).join("");
}

function renderResult() {
  const result = state.result;
  const image = document.querySelector("#result-image");
  image.src = result ? iconPath(result) : "assets/noodles.svg";
  image.alt = result ? result.name : "等待抽取";
  document.querySelector("#result-label").textContent = result ? "今天的答案是" : "今天的答案会出现在这里";
  document.querySelector("#result-name").textContent = result ? result.name : "准备好了吗";
  document.querySelector("#result-tip").textContent = result ? result.tip : "先选一个菜单来源，再点击下面的按钮。";
  document.querySelector("#banter-text").textContent = getBanter(state.drawCount);
  document.querySelector("#draw-actions").hidden = !result;
  const likeButton = document.querySelector("#like-result");
  likeButton.disabled = !result;
  likeButton.classList.toggle("is-liked", hasLiked(result));
  likeButton.setAttribute("aria-pressed", String(hasLiked(result)));
  document.querySelector("#like-label").textContent = hasLiked(result) ? "已赞" : "赞一下";
  document.querySelector("#like-count").textContent = `${likeCount(result)} 次点赞`;
}

function renderAll() {
  document.querySelectorAll(".source-tab").forEach(button => button.classList.toggle("is-active", button.dataset.source === state.source));
  document.querySelector("#category-filter").value = state.category;
  document.querySelector("#custom-entry").hidden = state.source === "common";
  document.querySelector("#draw-count").textContent = `第 ${state.drawCount} 次抽取`;
  renderMenuPreview(); renderHistory(); renderResult(); saveState();
}

function drawFood() {
  let items = candidateItems();
  if (!items.length) { setStatus("现在没有可抽取的选项，请先添加食物。", true); return null; }
  let available = items.filter(item => !state.used.includes(item.id));
  if (!available.length) { state.used = []; available = items; setStatus("这一轮已经抽完，候选菜单已重新开始。", false); }
  const selected = available[Math.floor(Math.random() * available.length)];
  state.used.push(selected.id);
  state.result = selected;
  state.drawCount += 1;
  state.history = [selected, ...state.history.filter(item => item.id !== selected.id)].slice(0, 8);
  saveState(); return selected;
}

function animateDraw() {
  const button = document.querySelector("#draw-food");
  const card = document.querySelector("#result-card");
  const items = candidateItems();
  if (!items.length) {
    setStatus("现在没有可抽取的选项，请先添加食物。", true);
    return;
  }
  button.disabled = true; card.classList.add("is-spinning"); setStatus("小厨师正在翻菜单……", false);
  let index = 0;
  const timer = setInterval(() => {
    const item = items[index % items.length];
    document.querySelector("#result-image").src = iconPath(item);
    document.querySelector("#result-name").textContent = item.name;
    index += 1;
  }, 90);
  setTimeout(() => {
    clearInterval(timer); card.classList.remove("is-spinning");
    const selected = drawFood();
    button.disabled = false;
    if (selected) { setStatus("抽到了，今天就吃它吧。", false); renderAll(); }
  }, 900);
}

function setStatus(message, isError) { const element = document.querySelector("#status-line"); element.textContent = message; element.style.color = isError ? "var(--orange)" : "var(--muted)"; }
function escapeHtml(value) { return value.replace(/[&<>'"]/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[char])); }

document.querySelectorAll(".source-tab").forEach(button => button.addEventListener("click", () => { state.source = button.dataset.source; renderAll(); }));
document.querySelector("#category-filter").addEventListener("change", event => { state.category = event.target.value; state.used = []; renderAll(); });
document.querySelector("#add-foods").addEventListener("click", () => {
  const input = document.querySelector("#food-input");
  const names = parseFoods(input.value);
  state.customFoods = [...new Set([...state.customFoods, ...names])]; input.value = ""; setStatus(names.length ? `已加入 ${names.length} 个自定义选项。` : "没有识别到新的选项。", !names.length); renderAll();
});
document.querySelector("#clear-custom").addEventListener("click", () => { state.customFoods = []; state.used = []; renderAll(); setStatus("自定义菜单已经清空。", false); });
document.querySelector("#draw-food").addEventListener("click", animateDraw);
document.querySelector("#reroll-result").addEventListener("click", animateDraw);
document.querySelector("#like-result").addEventListener("click", () => {
  if (!state.result) return;
  const id = state.result.id;
  if (hasLiked(state.result)) {
    state.likedResults = state.likedResults.filter(itemId => itemId !== id);
    state.likes[id] = Math.max(0, likeCount(state.result) - 1);
    setStatus("已取消点赞。", false);
  } else {
    state.likedResults = [...state.likedResults, id];
    state.likes[id] = likeCount(state.result) + 1;
    setStatus("收到你的点赞了。", false);
  }
  saveState(); renderResult();
});
document.querySelector("#accept-result").addEventListener("click", () => setStatus("决定好了，祝你吃得开心。", false));
document.querySelector("#skip-result").addEventListener("click", () => { if (state.result) state.excluded = [...new Set([...state.excluded, state.result.id])]; state.result = null; saveState(); renderAll(); setStatus("这个选项已从当前菜单移除。", false); });
document.querySelector("#reset-round").addEventListener("click", () => { state.used = []; state.excluded = []; state.result = null; state.drawCount = 0; renderAll(); setStatus("本轮已经重新开始。", false); });
document.querySelector("#clear-history").addEventListener("click", () => { state.history = []; saveState(); renderHistory(); setStatus("抽取记录已清空。", false); });

renderAll();

