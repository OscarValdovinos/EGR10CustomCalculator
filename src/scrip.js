let currentValue = "";
let degrees = true;
let justCalculated = false;

const display = document.getElementById("result");

const buttons = document.querySelectorAll("#keys button");

function updateDisplay() {
  display.value = currentValue;
}

display.addEventListener("input", function () {
  currentValue = display.value;
  justCalculated = false;
});

display.addEventListener("keydown", function (event) {

  if (event.key === "Enter" || event.key === "=") {

    event.preventDefault();
    evaluateResult();

  } else if (event.key === "Escape") {

    currentValue = "";
    justCalculated = false;
    updateDisplay();

  }

});

for (const button of buttons) {

  button.addEventListener("click", function () {

    const value = button.dataset.key || button.textContent.trim();

    if (value === "mode") {

      degrees = !degrees;
      button.textContent = degrees ? "DEG" : "RAD";
      return;

    }

    if (value === "=") {

      evaluateResult();
      return;

    }

    if (value === "AC") {

      currentValue = "";

    } else if (value === "back") {

      currentValue = currentValue === "Error"
        ? ""
        : currentValue.slice(0, -1);

    } else {

      if (currentValue === "Error" ||
          (justCalculated && !/^[+\-×÷^%]$/.test(value))) {

        currentValue = "";

      }

      currentValue += value;

    }

    justCalculated = false;

    updateDisplay();

  });

}

function evaluateResult() {

  if (!currentValue.trim()) return;

  try {

    let convertedValue = currentValue
      .replace(/×/g, "*")
      .replace(/÷/g, "/")
      .replace(/−/g, "-")
      .replace(/\s/g, "");

    let balance = 0;

    for (const char of convertedValue) {

      if (char === "(") balance++;

      if (char === ")") balance--;

      if (balance < 0) {
        throw new Error("Invalid parenthesis");
      }

    }

    convertedValue += ")".repeat(balance);

    const result = calculate(convertedValue);

    if (!Number.isFinite(result)) {
      throw new Error("Invalid result");
    }

    currentValue = String(Number(result.toPrecision(14)));

    justCalculated = true;

  } catch (error) {

    console.error(error);

    currentValue = "Error";

    justCalculated = false;

  }

  updateDisplay();

}

function calculate(expression) {

  const tokens = expression.match(
    /(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?|sin|cos|tan|log|ln|sqrt|√|π|e|[()+\-*/^%]/g
  ) || [];

  if (tokens.join("") !== expression) {
    throw new Error("Invalid expression");
  }

  let i = 0;

  function take(token) {

    if (tokens[i] !== token) return false;

    i++;

    return true;

  }

  function atom() {

    const token = tokens[i++];

    if (token === "(") {

      const n = sum();

      if (!take(")")) {
        throw new Error("Missing parenthesis");
      }

      return n;

    }

    if (token === "π") return Math.PI;

    if (token === "e") return Math.E;

    if (["sin", "cos", "tan", "ln", "log", "√", "sqrt"].includes(token)) {

      if (!take("(")) {
        throw new Error("Missing parenthesis");
      }

      const n = sum();

      if (!take(")")) {
        throw new Error("Missing parenthesis");
      }

      const angle = degrees ? n * Math.PI / 180 : n;

      const functions = {

        sin: () => Math.sin(angle),

        cos: () => Math.cos(angle),

        tan: () => Math.abs(Math.cos(angle)) < 1e-14
          ? NaN
          : Math.tan(angle),

        ln: () => Math.log(n),

        log: () => Math.log10(n),

        "√": () => Math.sqrt(n),

        sqrt: () => Math.sqrt(n)

      };

      return functions[token]();

    }

    if (token === undefined || !Number.isFinite(Number(token))) {
      throw new Error("Invalid number");
    }

    return Number(token);

  }

  function power() {

    let n = atom();

    while (take("%")) {

      n /= 100;

    }

    if (take("^")) {

      n = n ** unary();

    }

    return n;

  }

  function unary() {

    if (take("+")) return unary();

    if (take("-")) return -unary();

    return power();

  }

  function product() {

    let n = unary();

    while (true) {

      if (take("*")) {

        n *= unary();

      } else if (take("/")) {

        n /= unary();

      } else if (
        ["(", "π", "e", "sin", "cos", "tan",
         "ln", "log", "√", "sqrt"].includes(tokens[i])
      ) {

        n *= unary();

      } else {

        return n;

      }

    }

  }

  function sum() {

    let n = product();

    while (true) {

      if (take("+")) {

        n += product();

      } else if (take("-")) {

        n -= product();

      } else {

        return n;

      }

    }

  }

  const result = sum();

  if (i !== tokens.length) {
    throw new Error("Invalid expression");
  }

  return result;

}

document.getElementById("status").hidden = true;
