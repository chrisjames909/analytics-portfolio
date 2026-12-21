"use strict";

const report = document.querySelector("main").dataset.report;
const segment = document.querySelector("#segment");
const channel = document.querySelector("#channel");
const quarter = document.querySelector("#quarter");
const number = new Intl.NumberFormat("en-US");
const dollars = new Intl.NumberFormat("en-US", {
  style: "currency", currency: "USD", maximumFractionDigits: 0
});
const percent = new Intl.NumberFormat("en-US", { style: "percent", maximumFractionDigits: 1 });
const monthLabel = new Intl.DateTimeFormat("en-US", { month: "short", timeZone: "UTC" });
const money = cents => dollars.format(cents / 100);
const sum = (rows, key) => rows.reduce((total, row) => total + row[key], 0);
const divide = (value, total) => total ? value / total : null;
const rate = value => value === null ? "—" : percent.format(value);
const onTime = rows => divide(sum(rows, "on_time"), sum(rows, "on_time") + sum(rows, "late"));

function make(tag, className, contents) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (contents !== undefined) element.textContent = contents;
  return element;
}

function group(rows, keyOf) {
  const groups = new Map();
  for (const row of rows) {
    const key = keyOf(row);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(row);
  }
  return [...groups];
}

function fillSelect(select, key) {
  for (const option of [...new Set(window.REPORT_DATA.map(row => row[key]))].sort()) {
    select.add(new Option(option, option));
  }
}

function kpi(label, value) {
  const card = make("div", "kpi");
  card.append(make("span", "", label), make("strong", "", value));
  return card;
}

function bar(value, max, label, tone) {
  const line = make("div", "bar-line");
  const track = make("div", "track");
  track.setAttribute("aria-hidden", "true");
  const fill = make("span", "fill " + tone);
  fill.style.width = (max ? Math.min(100, 100 * value / max) : 0) + "%";
  track.append(fill);
  const display = make("span", "", label);
  if (tone === "plan") display.setAttribute("aria-label", "Target " + label);
  line.append(track, display);
  return line;
}

function trend(rows) {
  const monthly = group(rows, row => row.month);
  const max = report === "revenue"
    ? Math.max(1, ...monthly.map(([, values]) => Math.max(sum(values, "net"), sum(values, "target"))))
    : 1;
  return monthly.map(([month, values]) => {
    const item = make("div", "trend-row");
    const measures = make("div");
    if (report === "delivery") {
      const result = onTime(values);
      measures.append(bar(result ?? 0, 1, rate(result), result !== null && result < .9 ? "below" : "actual"));
    } else if (report === "retention") {
      const churnRate = divide(sum(values, "churned"), sum(values, "customers"));
      measures.append(bar(churnRate ?? 0, 1, rate(churnRate), "actual"));
    } else {
      const actual = sum(values, "net");
      const target = sum(values, "target");
      measures.append(bar(actual, max, money(actual), "actual"), bar(target, max, money(target), "plan"));
    }
    item.append(make("time", "", monthLabel.format(new Date(month + "-01T00:00:00Z"))), measures);
    return item;
  });
}

function tableRow(label, values, negative) {
  const tr = make("tr");
  const title = make("th", "", label);
  title.scope = "row";
  tr.append(title);
  values.forEach((value, index) => tr.append(
    make("td", negative && index === values.length - 1 ? "negative" : "", value)
  ));
  return tr;
}

function deliverySummary(rows) {
  const completed = sum(rows, "on_time") + sum(rows, "late");
  const transit = divide(sum(rows, "transit_days"), completed);
  const regions = group(rows, row => row.segment).sort((a, b) => sum(b[1], "late") - sum(a[1], "late"));
  const [topName, topRows] = regions[0];
  const topCount = sum(topRows, "late");
  return {
    cards: [kpi("Total orders", number.format(sum(rows, "orders"))), kpi("On-time rate", rate(onTime(rows))),
      kpi("Late deliveries", number.format(sum(rows, "late"))),
      kpi("Average transit", transit === null ? "—" : transit.toFixed(1) + " days")],
    table: regions.map(([name, region]) => {
      const result = onTime(region);
      return tableRow(name, [number.format(sum(region, "orders")), number.format(sum(region, "late")),
        number.format(sum(region, "cancelled")), rate(result)], result !== null && result < .9);
    }),
    finding: topCount ? topName + " accounts for " + rate(divide(topCount, sum(rows, "late"))) +
      " of late deliveries in this view. Review dispatch and transit records there first." : "No late deliveries in this view."
  };
}

function revenueSummary(rows) {
  const actual = sum(rows, "net");
  const plan = sum(rows, "target");
  const variance = actual - plan;
  const entries = group(rows, row => JSON.stringify([row.segment, row.channel])).map(([key, values]) => {
    const [category, salesChannel] = JSON.parse(key);
    const net = sum(values, "net");
    const target = sum(values, "target");
    return { category, salesChannel, net, target, variance: net - target };
  }).sort((a, b) => a.variance - b.variance);
  const lowest = entries[0];
  return {
    cards: [kpi("Net revenue", money(actual)), kpi("Revenue target", money(plan)),
      kpi("Variance to plan", money(variance)), kpi("Plan attainment", rate(divide(actual, plan)))],
    table: entries.map(entry => tableRow(entry.category, [entry.salesChannel, money(entry.net),
      money(entry.target), money(entry.variance)], entry.variance < 0)),
    finding: lowest.variance < 0 ? lowest.category + " / " + lowest.salesChannel + " has the largest shortfall (" +
      money(-lowest.variance) + ") in this view. Compare order volume, discounts, and refunds before assigning a cause." :
      "Every category and channel in this view met its revenue target."
  };
}

function retentionSummary(rows) {
  const customers = sum(rows, "customers");
  const cancellations = sum(rows, "churned");
  const highRiskLost = sum(rows.filter(row => row.channel === "High"), "churn_mrr");
  const tiers = ["High", "Medium", "Low"].flatMap(tier => {
    const population = rows.filter(row => row.channel === tier);
    if (!population.length) return [];
    const count = sum(population, "customers");
    const lost = sum(population, "churned");
    return [tableRow(tier, [number.format(count), number.format(lost),
      rate(divide(lost, count)), money(sum(population, "churn_mrr"))], false)];
  });
  return {
    cards: [kpi("Customers", number.format(customers)), kpi("30-day churn", rate(divide(cancellations, customers))),
      kpi("Monthly fees lost", money(sum(rows, "churn_mrr"))), kpi("Pilot scenario", money(highRiskLost * .1))],
    table: tiers,
    finding: "The pilot scenario assumes outreach prevents 10% of lost monthly subscription revenue in the high-risk tier. " +
      "Compare outreach against a holdout before forecasting savings."
  };
}

const summaries = { delivery: deliverySummary, revenue: revenueSummary, retention: retentionSummary };

function render() {
  const rows = window.REPORT_DATA.filter(row => {
    const rowQuarter = Math.ceil(Number(row.month.slice(5, 7)) / 3);
    return (!segment.value || row.segment === segment.value) &&
      (!channel?.value || row.channel === channel.value) &&
      (!quarter.value || rowQuarter === Number(quarter.value));
  });
  if (!rows.length) {
    document.querySelector("#summary").replaceChildren();
    document.querySelector("#trend").replaceChildren();
    document.querySelector("#breakdown").replaceChildren();
    document.querySelector("#finding").textContent = "No records match these filters.";
    return;
  }
  const summary = summaries[report](rows);
  document.querySelector("#summary").replaceChildren(...summary.cards);
  document.querySelector("#trend").replaceChildren(...trend(rows));
  document.querySelector("#breakdown").replaceChildren(...summary.table);
  document.querySelector("#finding").textContent = summary.finding;
}

fillSelect(segment, "segment");
if (channel) fillSelect(channel, "channel");
document.querySelector(".filters").addEventListener("change", render);
render();
