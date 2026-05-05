# eBay Automation Framework

End-to-end test automation framework for eBay, implementing the required assignment functions:

1. `searchItemsByNameUnderPrice(query, maxPrice, limit)`
2. `addItemsToCart(urls)`
3. `assertCartTotalNotExceeds(budgetPerItem, itemsCount)`
4. Authentication (guest mode stub)

Built with **Python 3.12**, **Playwright**, and **pytest**, following the **Page Object Model (POM)** and clean architecture principles.

---

## 🔧 Getting Started

### Prerequisites

- Python 3.10+
- Git
- (Optional) Allure CLI for reports

---

### Installation

```bash
git clone https://github.com/yoav238/ebay-automation.git
cd ebay-automation

python -m venv venv
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
playwright install chromium
```

---

### Run Tests

```bash
pytest
```

Optional:

```bash
pytest -m smoke
pytest -v -s
```

---

## 🏗 Architecture

The project is structured in layers:

- **tests/** → test scenarios (pytest)
- **services/** → business logic (search, cart, auth)
- **pages/** → Page Object Model (UI interaction)
- **utils/** → helpers (logging, price parsing)
- **config/** → environment configuration

### Key Design Principles

- Separation of concerns (Pages vs Services)
- Reusability and readability
- Data-driven testing (JSON scenarios)

---

## 📊 Data-Driven Testing

Test scenarios are defined in:

```
data/test_data.json
```

Each scenario includes:
- search query
- max item price
- max number of items
- max cart total

---

## 📸 Logging & Reports

- Console logging during execution
- Log files in `reports/logs/`
- Screenshots on failure
- Playwright traces on failure
- Allure results in `reports/allure-results/`

To view Allure report:

```bash
allure serve reports/allure-results
```

---

## ⚠️ Assumptions & Limitations

### Authentication

- Implemented as **guest mode (stub)**
- eBay allows cart operations without login
- Real login is avoided due to CAPTCHA / bot detection

---

### Currency

- Prices are taken as displayed
- No currency conversion is performed

---

### Variant Selection

- Random/first available variant is selected
- Some items may be skipped if selection fails

---

### Known Issue: CAPTCHA / Bot Detection

During repeated automated runs, eBay may trigger CAPTCHA protection.

**Impact:**
- Blocks navigation
- Cart may appear empty

**Reason:**
- High-frequency automated requests
- Detectable automation signals (Playwright)
- IP-based rate limiting

**Mitigation (not implemented, but known):**
- Use proxies / IP rotation
- Apply Playwright stealth techniques
- Reuse session (`storageState`)
- Add realistic delays

👉 This is an external limitation of the website, not a framework issue.
Note: Tests may fail due to eBay bot-detection (CAPTCHA).
This is an external system limitation and not a framework defect.
---

## 📁 Project Structure

```
ebay-automation/
├── pages/
├── services/
├── tests/
├── utils/
├── config/
├── data/
├── README.md
├── ReadMeAIBugs.md
```

---

## 🧪 Submission Notes

- All required functions are implemented
- Framework follows POM + service layer separation
- Tests are data-driven
- Logging and reporting are included
- CAPTCHA limitation is documented and understood

---

## 🔗 Repository

https://github.com/yoav238/ebay-automation

