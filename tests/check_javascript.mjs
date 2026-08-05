import fs from "node:fs";

const files = [
  "app/static/student.html",
  "app/static/teacher.html",
];

for (const file of files) {
  const source = fs.readFileSync(file, "utf8");
  const match = source.match(/<script>([\s\S]*?)<\/script>/i);
  if (!match) {
    throw new Error(`No script block found in ${file}`);
  }

  new Function(match[1]);
  console.log(`${file}: JavaScript syntax PASS`);
}
