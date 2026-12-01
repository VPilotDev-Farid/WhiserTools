const fs = require("fs");
const vm = require("vm");

const target = process.argv[2];

if (!target) {
  process.stderr.write("A source file path is required.\n");
  process.exit(2);
}

try {
  const source = fs.readFileSync(target, "utf8");
  new vm.Script(source, { filename: target });
} catch (error) {
  process.stderr.write(String(error.stack || error) + "\n");
  process.exit(1);
}
