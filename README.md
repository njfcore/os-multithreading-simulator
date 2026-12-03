# OS Multithreading Simulator

**Language / زبان:** [English](#english) | [فارسی](#فارسی)

---

<a id="english"></a>

## 🇬🇧 English

### Overview

**OS Multithreading Simulator** is an Operating Systems course project that simulates an **online store order-processing system** using multiple threads. A fixed number of orders is split among `K` worker threads, and each thread processes its share concurrently. The project lets you observe how the number of threads affects **execution time, speedup, and efficiency**, both through a live GUI dashboard and through automated experiments.

### Features

- **Static order distribution**: orders are divided as equally as possible among threads.
- **Multithreaded workers**: each thread processes its orders independently (each order takes 1 second, simulated with `time.sleep`).
- **Live GUI dashboard** (Tkinter + Matplotlib):
  - Total orders, active threads, completed orders, and elapsed time
  - Overall progress bar
  - Per-thread monitoring table (orders, completed, progress, status, execution time)
  - Live bar chart of completed orders per thread
  - Simulation log
  - Start / Stop controls
- **Automated experiments** with 12 different thread counts (1 to 150).
- **Performance metrics**: total time, max thread time, speedup, and efficiency, saved to CSV.
- **Result visualization**: charts for execution time, speedup, and efficiency.

### Project Structure

```
os-multithreading-simulator/
├── dashboard.py          # Tkinter GUI dashboard
├── distribution.py       # Static distribution of orders among threads
├── worker.py             # Thread worker that processes orders
├── simulation.py         # Creates threads and runs a full simulation
├── experiments.py        # Runs experiments with different thread counts
└── visualize_results.py  # Generates charts from the experiment results
```

### How It Works

1. **Distribution** (`distribution.py`): `distribute_orders(total_orders, thread_count)` splits the order IDs using static distribution. Each thread gets `total_orders // thread_count` orders, and the first `total_orders % thread_count` threads get one extra order.

   Example: 10 orders and 3 threads → `[1, 2, 3, 4]`, `[5, 6, 7]`, `[8, 9, 10]`.

2. **Worker** (`worker.py`): `process_orders(...)` processes the orders of one thread. Before each order it checks a `stop_event`, so the simulation can be stopped safely. It reports progress through an optional `progress_callback` (events: `thread_started`, `order_completed`, `thread_finished`, `thread_stopped`).

3. **Simulation** (`simulation.py`): `run_simulation(...)` distributes the orders, starts one thread per worker, waits for all of them to finish, and returns the total time and the execution time of each thread.

4. **Dashboard** (`dashboard.py`): the simulation runs in a background thread. Workers push events into a `queue.Queue`, and the GUI reads this queue every 100 ms to update the table, chart, progress bar, and log. This keeps the interface responsive and avoids touching Tkinter widgets from worker threads.

5. **Experiments** (`experiments.py`): runs the simulation for 100 orders with `K = 1, 3, 5, 8, 10, 20, 25, 50, 75, 100, 120, 150` threads and computes:

   - **Speedup** = `T(1) / T(K)`
   - **Efficiency** = `Speedup / K × 100`

   Results are saved to `experiments_results.csv`.

6. **Visualization** (`visualize_results.py`): reads the CSV file and generates `execution_time.png`, `speedup.png`, and `efficiency.png`.

### Requirements

- Python 3.8 or higher
- Tkinter (included with the standard Python installer on Windows and macOS)
- Matplotlib

```bash
pip install -r requirements.txt
```

### Usage

**Run the GUI dashboard:**

```bash
python dashboard.py
```

Enter the number of orders (1–10000) and threads (1–150), then click **Start Simulation**. Use **Stop Simulation** to stop early; active orders finish and progress is preserved.

**Run the experiments:**

```bash
python experiments.py
```

**Generate the charts:**

```bash
python visualize_results.py
```

### Expected Results

Since each order takes about 1 second, the ideal total time for `N` orders and `K` threads is roughly `ceil(N / K)` seconds. For 100 orders:

| Threads (K) | Ideal time (s) |
|:-----------:|:--------------:|
| 1           | 100            |
| 5           | 20             |
| 10          | 10             |
| 20          | 5              |
| 50          | 2              |
| 100         | 1              |
| 150         | 1              |

Speedup grows almost linearly at first, then flattens. Once `K` exceeds the number of orders, the extra threads have no work, so **efficiency drops sharply**. Real measurements are slightly higher than the ideal values because of thread creation and scheduling overhead.

### Output Files

| File                      | Description                           |
|---------------------------|---------------------------------------|
| `experiments_results.csv` | Raw experiment results                |
| `execution_time.png`      | Number of threads vs. execution time  |
| `speedup.png`             | Number of threads vs. speedup         |
| `efficiency.png`          | Number of threads vs. efficiency      |




## 👤 Author

Amirreza Rajaei, Operating Systems course, Yazd University.

---

<a id="persian"></a>

<div dir="rtl">

<div align="center">

<a id="فارسی"></a>

<div dir="rtl" align="right">

## 🇮🇷 فارسی

### معرفی

**شبیه‌ساز چندنخی سیستم‌عامل** یک پروژه برای درس سیستم‌عامل است که فرایند **پردازش سفارش‌های یک فروشگاه اینترنتی** را با استفاده از چند نخ (Thread) شبیه‌سازی می‌کند. تعداد مشخصی سفارش بین `K` نخ کارگر تقسیم می‌شود و هر نخ سهم خودش را به‌صورت هم‌زمان پردازش می‌کند. با این پروژه می‌توان تأثیر تعداد نخ‌ها را بر **زمان اجرا، سرعت‌افزایی (Speedup) و بهره‌وری (Efficiency)** هم از طریق داشبورد گرافیکی زنده و هم از طریق آزمایش‌های خودکار بررسی کرد.

### ویژگی‌ها

- **توزیع ایستا (Static)** سفارش‌ها: سفارش‌ها تا حد امکان به‌طور مساوی بین نخ‌ها تقسیم می‌شوند.
- **نخ‌های کارگر**: هر نخ سفارش‌های خودش را مستقل پردازش می‌کند (پردازش هر سفارش ۱ ثانیه است و با `time.sleep` شبیه‌سازی می‌شود).
- **داشبورد گرافیکی زنده** (Tkinter + Matplotlib):
  - تعداد کل سفارش‌ها، نخ‌های فعال، سفارش‌های تکمیل‌شده و زمان سپری‌شده
  - نوار پیشرفت کلی
  - جدول پایش نخ‌ها (سفارش‌ها، تکمیل‌شده، پیشرفت، وضعیت، زمان اجرا)
  - نمودار میله‌ای زنده از سفارش‌های تکمیل‌شده برای هر نخ
  - لاگ شبیه‌سازی
  - دکمه‌های شروع و توقف
- **آزمایش‌های خودکار** با ۱۲ تعداد نخ مختلف (از ۱ تا ۱۵۰).
- **معیارهای کارایی**: زمان کل، بیشترین زمان یک نخ، Speedup و Efficiency که در فایل CSV ذخیره می‌شوند.
- **مصورسازی نتایج**: نمودار زمان اجرا، سرعت‌افزایی و بهره‌وری.

### ساختار پروژه

</div>

```
os-multithreading-simulator/
├── dashboard.py          # داشبورد گرافیکی (Tkinter)
├── distribution.py       # توزیع ایستای سفارش‌ها بین نخ‌ها
├── worker.py             # نخ کارگر برای پردازش سفارش‌ها
├── simulation.py         # ساخت نخ‌ها و اجرای کامل شبیه‌سازی
├── experiments.py        # اجرای آزمایش‌ها با تعداد نخ‌های مختلف
└── visualize_results.py  # تولید نمودار از نتایج آزمایش‌ها
```

<div dir="rtl" align="right">

### نحوه کار

۱. **توزیع** (`distribution.py`): تابع `distribute_orders(total_orders, thread_count)` شناسه سفارش‌ها را به‌صورت ایستا تقسیم می‌کند. هر نخ `total_orders // thread_count` سفارش می‌گیرد و به `total_orders % thread_count` نخ اول، یک سفارش اضافه داده می‌شود.

   مثال: ۱۰ سفارش و ۳ نخ ← `[1, 2, 3, 4]`، `[5, 6, 7]`، `[8, 9, 10]`.

۲. **نخ کارگر** (`worker.py`): تابع `process_orders(...)` سفارش‌های یک نخ را پردازش می‌کند. پیش از هر سفارش، `stop_event` بررسی می‌شود تا شبیه‌سازی بتواند به‌صورت ایمن متوقف شود. پیشرفت از طریق `progress_callback` اختیاری گزارش می‌شود (رویدادهای `thread_started`، `order_completed`، `thread_finished` و `thread_stopped`).

۳. **شبیه‌سازی** (`simulation.py`): تابع `run_simulation(...)` سفارش‌ها را توزیع می‌کند، برای هر کارگر یک نخ می‌سازد، منتظر پایان همه می‌ماند و زمان کل و زمان اجرای هر نخ را برمی‌گرداند.

۴. **داشبورد** (`dashboard.py`): شبیه‌سازی در یک نخ پس‌زمینه اجرا می‌شود. نخ‌های کارگر رویدادها را در یک `queue.Queue` قرار می‌دهند و رابط گرافیکی هر ۱۰۰ میلی‌ثانیه این صف را می‌خواند و جدول، نمودار، نوار پیشرفت و لاگ را به‌روزرسانی می‌کند. به این ترتیب رابط کاربری روان می‌ماند و نخ‌های کارگر مستقیماً به ویجت‌های Tkinter دست نمی‌زنند.

۵. **آزمایش‌ها** (`experiments.py`): شبیه‌سازی را برای ۱۰۰ سفارش و `K = 1, 3, 5, 8, 10, 20, 25, 50, 75, 100, 120, 150` نخ اجرا می‌کند و این معیارها را محاسبه می‌کند:

   - **Speedup** = `T(1) / T(K)`
   - **Efficiency** = `Speedup / K × 100`

   نتایج در فایل `experiments_results.csv` ذخیره می‌شوند.

۶. **مصورسازی** (`visualize_results.py`): فایل CSV را می‌خواند و تصاویر `execution_time.png`، `speedup.png` و `efficiency.png` را تولید می‌کند.

### پیش‌نیازها

- پایتون نسخه ۳.۸ یا بالاتر
- Tkinter (همراه نصب‌کننده استاندارد پایتون در ویندوز و macOS)
- Matplotlib

</div>

```bash
pip install -r requirements.txt
```

<div dir="rtl" align="right">

### نحوه اجرا

**اجرای داشبورد گرافیکی:**

</div>

```bash
python dashboard.py
```

<div dir="rtl" align="right">

تعداد سفارش‌ها (۱ تا ۱۰۰۰۰) و تعداد نخ‌ها (۱ تا ۱۵۰) را وارد کنید و روی **Start Simulation** بزنید. برای توقف زودهنگام از **Stop Simulation** استفاده کنید؛ سفارش‌های در حال پردازش تمام می‌شوند و پیشرفت حفظ می‌شود.

**اجرای آزمایش‌ها:**

</div>

```bash
python experiments.py
```

<div dir="rtl" align="right">

**تولید نمودارها:**

</div>

```bash
python visualize_results.py
```

<div dir="rtl" align="right">

### نتایج مورد انتظار

چون پردازش هر سفارش حدود ۱ ثانیه طول می‌کشد، زمان ایده‌آل برای `N` سفارش و `K` نخ تقریباً `ceil(N / K)` ثانیه است. برای ۱۰۰ سفارش:

| تعداد نخ (K) | زمان ایده‌آل (ثانیه) |
|:------------:|:--------------------:|
| ۱            | ۱۰۰                  |
| ۵            | ۲۰                   |
| ۱۰           | ۱۰                   |
| ۲۰           | ۵                    |
| ۵۰           | ۲                    |
| ۱۰۰          | ۱                    |
| ۱۵۰          | ۱                    |

Speedup در ابتدا تقریباً خطی رشد می‌کند و سپس ثابت می‌شود. وقتی `K` از تعداد سفارش‌ها بیشتر شود، نخ‌های اضافه کاری ندارند و **بهره‌وری به‌شدت کاهش می‌یابد**. زمان‌های واقعی به‌دلیل سربار ساخت و زمان‌بندی نخ‌ها کمی از مقادیر ایده‌آل بیشتر است.

### فایل‌های خروجی

| فایل                      | توضیح                              |
|---------------------------|------------------------------------|
| `experiments_results.csv` | نتایج خام آزمایش‌ها                |
| `execution_time.png`      | تعداد نخ‌ها در برابر زمان اجرا     |
| `speedup.png`             | تعداد نخ‌ها در برابر Speedup       |
| `efficiency.png`          | تعداد نخ‌ها در برابر Efficiency    |


## 👤 سازنده

امیررضا رجائی، درس سیستم های عامل، دانشگاه یزد.

</div>

