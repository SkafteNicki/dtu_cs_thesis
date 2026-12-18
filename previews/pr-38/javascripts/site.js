/* Behaviour for the thesis guide: the date planner on the front page and
   checklists that remember what you ticked. No dependencies. */
(() => {
  const DAY = 864e5
  const store = {
    get(key) {
      try { return JSON.parse(localStorage.getItem(key)) } catch { return null }
    },
    set(key, value) {
      try { localStorage.setItem(key, JSON.stringify(value)) } catch { /* private mode */ }
    },
  }

  /* --- Rules, see the FAQ ("How long does the thesis take?") -------------- */

  const SIZES = { msc: [30, 32.5, 35], bsc: [15, 17.5, 20] }
  const MSC_MONTHS = { 30: 5, 32.5: 5.5, 35: 6 }
  const WEEKS_PER_ECTS = 3 / 5 // 15 ECTS is 9 weeks, 5 ECTS of courses adds 3
  const BSC_MAX_WEEKS = 18

  const addDays = (date, days) =>
    new Date(date.getFullYear(), date.getMonth(), date.getDate() + Math.round(days))

  // Clamps to the end of shorter months: 31 January + 1 month is 28 February
  function addMonths(date, months) {
    const whole = Math.floor(months)
    const last = new Date(date.getFullYear(), date.getMonth() + whole + 1, 0).getDate()
    const result = new Date(date.getFullYear(), date.getMonth() + whole, Math.min(date.getDate(), last))
    return addDays(result, (months - whole) * 30)
  }

  // Rounded, because a day is 23 or 25 hours long when the clocks change
  const daysBetween = (a, b) => Math.round((b - a) / DAY)

  function schedule({ level, ects, start, courses }) {
    let end
    if (level === "msc") {
      end = addDays(addMonths(start, MSC_MONTHS[ects]), courses * WEEKS_PER_ECTS * 7)
    } else {
      end = addDays(start, Math.min((ects + courses) * WEEKS_PER_ECTS, BSC_MAX_WEEKS) * 7)
    }
    const total = daysBetween(start, end)
    const at = (name, date) => ({ name, date, x: (daysBetween(start, date) / total) * 1200 })
    const dates = [
      at("Start", start),
      at("Project plan", addMonths(start, 1)),
      at("Scope fixed", addDays(start, total / 3)),
      at("Stop experiments", addDays(start, (total * 5) / 6)),
      at("Hand-in", end),
      { name: "Defense by", date: addDays(end, 14), x: 1306 },
    ].sort((a, b) => a.date - b.date)
    return { dates, total, end }
  }

  // The usual start dates are early January and late August
  function defaultStart(today) {
    const monday = (year, month, day) => {
      const date = new Date(year, month, day)
      return addDays(date, (8 - date.getDay()) % 7)
    }
    const year = today.getFullYear()
    return [monday(year, 0, 2), monday(year, 7, 25), monday(year + 1, 0, 2)].find((d) => d >= today)
  }

  const iso = (d) =>
    [d.getFullYear(), String(d.getMonth() + 1).padStart(2, "0"), String(d.getDate()).padStart(2, "0")].join("-")

  function parseDate(value) {
    const [y, m, d] = value.split("-").map(Number)
    return y > 2000 && y < 2100 && m && d ? new Date(y, m - 1, d) : null
  }

  const dayMonth = new Intl.DateTimeFormat("en-GB", { weekday: "short", day: "numeric", month: "short" })

  /* --- Planner ------------------------------------------------------------ */

  function planner(root) {
    const form = root.querySelector("form")
    const pins = root.querySelector("[data-pins]")
    const leaders = root.querySelector("[data-leaders]")
    const list = root.querySelector("[data-dates]")
    const todayMark = root.querySelector("[data-today]")
    const status = root.querySelector("[data-status]")
    const button = root.querySelector("[data-ics]")
    const today = new Date(new Date().setHours(0, 0, 0, 0))
    const still = matchMedia("(prefers-reduced-motion: reduce)")
    let positions = null
    let frame = 0
    let current

    const fillSizes = (level, chosen) => {
      form.ects.replaceChildren(
        ...SIZES[level].map((n) => new Option(`${n} ECTS`, n, false, n === Number(chosen)))
      )
    }

    const saved = store.get("thesis-plan")
    const level = saved?.level === "bsc" ? "bsc" : "msc"
    form.level.value = level
    fillSizes(level, saved?.ects)
    form.start.value = parseDate(saved?.start ?? "") ? saved.start : iso(defaultStart(today))
    if (["5", "10", "15"].includes(saved?.courses)) form.courses.value = saved.courses

    // Each pin is joined to its date, which sits in one of six equal columns
    function draw(xs) {
      positions = xs
      pins.innerHTML = xs.map((x) => `<circle cx="${x}" cy="200" r="11"/>`).join("")
      leaders.innerHTML = xs
        .map((x, i) => `<path d="M${x} 200V398L${-13 + (i * 1334) / 6} 426V452"/>`)
        .join("")
    }

    function moveTo(target) {
      cancelAnimationFrame(frame)
      if (!positions || still.matches) return draw(target)
      const from = positions
      const begin = performance.now()
      const step = (now) => {
        const t = Math.min(Math.max((now - begin) / 450, 0), 1)
        const ease = 1 - (1 - t) ** 3
        draw(target.map((x, i) => from[i] + (x - from[i]) * ease))
        if (t < 1) frame = requestAnimationFrame(step)
      }
      frame = requestAnimationFrame(step)
    }

    function showStatus(start, plan) {
      const day = daysBetween(start, today)
      const part = day / plan.total
      const weeks = Math.ceil(plan.total / 7)
      const week = `Week ${Math.min(Math.floor(day / 7) + 1, weeks)} of ${weeks}.`
      const days = `${-day} ${day === -1 ? "day" : "days"}`
      const [text, link, label] =
        day < 0 ? [`${days} until you start.`, "before", "Get the preparation done"]
        : part < 1 / 3 ? [`${week} You are in the head, so keep exploring.`, "head", "Read Getting started"]
        : part < 5 / 6 ? [`${week} You are in the body, so stay focused.`, "body", "Read Code"]
        : part <= 1 ? [`${week} You are in the tail. Time to write.`, "tail", "Read Writing the thesis"]
        : ["You have handed in. Well done!", "after", "Read The defense"]
      const a = document.createElement("a")
      a.href = status.dataset[link]
      a.textContent = label
      status.replaceChildren(`${text} `, a)
      status.hidden = false
      const inside = part >= 0 && part <= 1
      todayMark.toggleAttribute("hidden", !inside)
      todayMark.setAttribute("transform", `translate(${inside ? part * 1200 : 0} 0)`)
    }

    function update(personal) {
      const start = parseDate(form.start.value)
      if (!start) return // half-typed date, keep the last valid plan
      const plan = schedule({
        level: form.level.value,
        ects: Number(form.ects.value),
        courses: Number(form.courses.value),
        start,
      })
      current = plan
      list.replaceChildren(
        ...plan.dates.map(({ name, date }) => {
          const item = document.createElement("li")
          const title = document.createElement("b")
          const time = document.createElement("time")
          title.textContent = name
          time.dateTime = iso(date)
          time.textContent = `${dayMonth.format(date)} ${date.getFullYear()}`
          item.append(title, time)
          return item
        })
      )
      moveTo(plan.dates.map((d) => d.x))
      if (personal) showStatus(start, plan)
    }

    form.addEventListener("submit", (event) => event.preventDefault())
    form.addEventListener("change", (event) => {
      if (event.target === form.level) fillSizes(form.level.value)
      if (!parseDate(form.start.value)) return
      store.set("thesis-plan", Object.fromEntries(new FormData(form)))
      update(true)
    })
    button.hidden = false
    button.addEventListener("click", () => downloadCalendar(current.dates))
    update(Boolean(saved))
  }

  function downloadCalendar(dates) {
    const compact = (d) => iso(d).replaceAll("-", "")
    const stamp = new Date().toISOString().replace(/[-:]|\.\d+/g, "")
    const events = dates.flatMap(({ name, date }) => [
      "BEGIN:VEVENT",
      `UID:${name.toLowerCase().replaceAll(" ", "-")}-${compact(date)}@dtu-thesis-guide`,
      `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${compact(date)}`,
      `DTEND;VALUE=DATE:${compact(addDays(date, 1))}`,
      `SUMMARY:Thesis: ${name} (estimate)`,
      "END:VEVENT",
    ])
    const text = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//DTU Compute Thesis Guide//EN", ...events, "END:VCALENDAR", ""]
    const url = URL.createObjectURL(new Blob([text.join("\r\n")], { type: "text/calendar" }))
    const a = Object.assign(document.createElement("a"), { href: url, download: "thesis-dates.ics" })
    a.click()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  /* --- Checklists: any `- [ ]` list in the Markdown ------------------------ */

  function checklists(article) {
    const boxes = [...article.querySelectorAll(".task-list-item input[type=checkbox]")]
    if (!boxes.length) return
    // Keyed on the text, so items can be reordered without mixing up the ticks
    const name = (box) => box.closest("li").textContent.trim().replace(/\s+/g, " ")
    const key = `checklist:${location.pathname}`
    const ticked = new Set(store.get(key) ?? [])

    const progress = document.createElement("p")
    progress.className = "progress"
    progress.innerHTML = "<progress></progress><span role=status></span><button type=button>Clear</button>"
    const [bar, label, clear] = progress.children
    bar.max = boxes.length
    bar.setAttribute("aria-label", "Checklist progress")

    const show = () => {
      const done = boxes.filter((box) => box.checked).length
      bar.value = done
      label.textContent = `${done} of ${boxes.length} done`
      clear.hidden = !done
    }
    const save = () => {
      store.set(key, boxes.filter((box) => box.checked).map(name))
      show()
    }
    for (const box of boxes) {
      box.checked = box.defaultChecked || ticked.has(name(box))
      box.setAttribute("aria-label", name(box))
      box.addEventListener("change", save)
      // The box itself is a small target, so the text ticks it too
      box.closest("li").addEventListener("click", (event) => {
        if (!event.target.closest("a, label, input")) box.click()
      })
    }
    clear.addEventListener("click", () => {
      for (const box of boxes) box.checked = false
      save()
    })
    article.querySelector("h1")?.after(progress)
    show()
  }

  function init() {
    const root = document.querySelector("[data-planner]:not([data-ready])")
    if (root) {
      root.dataset.ready = ""
      planner(root)
    }
    const article = document.querySelector("article:not([data-ready])")
    if (article) {
      article.dataset.ready = ""
      checklists(article)
    }
  }

  // Instant navigation swaps pages without reloading; document$ fires every time
  if (typeof document$ !== "undefined") document$.subscribe(init)
  else init()
})()
