const KEY = "spend-items";
let items = JSON.parse(localStorage.getItem(KEY) || "[]");
const $ = (id) => document.getElementById(id);

function save() { localStorage.setItem(KEY, JSON.stringify(items)); }

function render() {
  const filter = $("filter").value;
  const shown = items.filter((i) => filter === "all" || i.category === filter);
  $("list").innerHTML = "";
  for (const item of shown) {
    const li = document.createElement("li");
    li.textContent = `${item.name} (${item.category}) ${item.amount.toFixed(2)} `;
    const del = document.createElement("button");
    del.textContent = "Delete";
    del.onclick = () => { items = items.filter((x) => x.id !== item.id); save(); render(); };
    li.appendChild(del);
    $("list").appendChild(li);
  }
  $("total").textContent = shown.reduce((sum, i) => sum + i.amount, 0).toFixed(2);
}

$("add").addEventListener("submit", (event) => {
  event.preventDefault();
  items.push({ id: Date.now(), name: $("name").value.trim(), amount: Number($("amount").value), category: $("category").value });
  save();
  event.target.reset();
  render();
});
$("filter").addEventListener("change", render);
render();
