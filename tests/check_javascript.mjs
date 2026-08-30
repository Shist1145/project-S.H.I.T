import assert from "node:assert/strict";
import fs from "node:fs";


const files = [
  "app/static/student.html",
  "app/static/teacher.html",
];

const scripts = new Map();

for (const file of files) {
  const source = fs.readFileSync(file, "utf8");
  const match = source.match(/<script>([\s\S]*?)<\/script>/i);
  if (!match) {
    throw new Error(`No script block found in ${file}`);
  }

  new Function(match[1]);
  scripts.set(file, match[1]);
  console.log(`${file}: JavaScript syntax PASS`);
}


function createFakeElement(id = "") {
  const listeners = new Map();
  return {
    id,
    value: "",
    files: [],
    style: {},
    dataset: {},
    attributes: {},
    children: [],
    textContent: "",
    innerHTML: "",
    className: "",
    hidden: false,
    checked: false,
    disabled: false,
    clicked: false,
    focused: false,
    addEventListener(type, handler) {
      const handlers = listeners.get(type) || [];
      handlers.push(handler);
      listeners.set(type, handlers);
    },
    async fire(type, event = {}) {
      const testEvent = {
        preventDefault() {},
        ...event,
      };
      for (const handler of listeners.get(type) || []) {
        await handler(testEvent);
      }
      return testEvent;
    },
    setAttribute(name, value) {
      this.attributes[name] = value;
    },
    removeAttribute(name) {
      delete this.attributes[name];
      if (name === "src") this.src = "";
    },
    appendChild(child) {
      this.children.push(child);
    },
    select() {},
    focus() {
      this.focused = true;
    },
    click() {
      this.clicked = true;
    },
    remove() {
      this.removed = true;
    },
  };
}


async function checkStudentIteration4Behaviour() {
  const ids = [
    "reportForm",
    "errorMessage",
    "successMessage",
    "photo",
    "photoPreview",
    "photoPreviewImage",
    "removePhotoButton",
    "submitButton",
    "submitHelp",
    "createdTrackingBox",
    "createdTrackingReference",
    "copyTrackingReferenceButton",
    "downloadTrackingReferenceButton",
    "trackingReferenceSaved",
    "trackingSaveStatus",
    "trackingForm",
    "trackingReference",
    "trackingError",
    "trackingResult",
    "trackButton",
    "trackedIssueType",
    "trackedLocation",
    "trackedCreatedAt",
    "trackedStatus",
    "studentName",
    "location",
    "issueType",
    "priority",
    "description",
  ];
  const elements = Object.fromEntries(ids.map((id) => [id, createFakeElement(id)]));
  elements.createdTrackingBox.hidden = true;
  elements.reportForm.checkValidity = () => true;
  elements.reportForm.reset = () => {
    for (const id of ["studentName", "location", "issueType", "priority", "description"]) {
      elements[id].value = "";
    }
    elements.photo.value = "";
    elements.photo.files = [];
  };

  let copiedText = "";
  let lastDownloadLink = null;
  const windowListeners = new Map();
  const documentStub = {
    body: createFakeElement("body"),
    getElementById(id) {
      return elements[id];
    },
    createElement(tagName) {
      const element = createFakeElement(tagName);
      if (tagName === "a") lastDownloadLink = element;
      return element;
    },
    execCommand(command) {
      return command === "copy";
    },
  };
  const navigatorStub = {
    clipboard: {
      async writeText(text) {
        copiedText = text;
      },
    },
  };
  const windowStub = {
    addEventListener(type, handler) {
      const handlers = windowListeners.get(type) || [];
      handlers.push(handler);
      windowListeners.set(type, handlers);
    },
    setTimeout(handler) {
      handler();
    },
  };
  const urlStub = {
    createObjectURL() {
      return "blob:test-reference";
    },
    revokeObjectURL() {},
  };
  class BlobStub {
    constructor(parts, options) {
      this.parts = parts;
      this.options = options;
    }
  }
  class FormDataStub {
    constructor() {
      this.entries = [];
    }
    append(...entry) {
      this.entries.push(entry);
    }
  }
  const trackingReference = "0123456789abcdef0123456789abcdef";
  async function fetchStub(url, options) {
    assert.equal(url, "/api/reports");
    assert.equal(options.method, "POST");
    return {
      ok: true,
      async json() {
        return { trackingReference };
      },
    };
  }

  const runStudentScript = new Function(
    "document",
    "navigator",
    "window",
    "URL",
    "Blob",
    "FormData",
    "fetch",
    scripts.get("app/static/student.html"),
  );
  runStudentScript(
    documentStub,
    navigatorStub,
    windowStub,
    urlStub,
    BlobStub,
    FormDataStub,
    fetchStub,
  );

  assert.equal(elements.submitButton.disabled, true);
  assert.match(elements.submitHelp.textContent, /Complete all required fields/);

  const validReport = {
    studentName: "Iteration Four Student",
    location: "Y Block",
    issueType: "Water leak",
    priority: "High",
    description: "Water is leaking beside the sink.",
  };
  for (const [id, value] of Object.entries(validReport)) {
    elements[id].value = value;
  }
  await elements.reportForm.fire("input");
  assert.equal(elements.submitButton.disabled, false);
  assert.equal(elements.submitHelp.textContent, "Ready to submit.");

  await elements.reportForm.fire("submit");
  assert.equal(elements.createdTrackingBox.hidden, false);
  assert.equal(elements.createdTrackingReference.textContent, trackingReference);
  assert.equal(elements.trackingReferenceSaved.checked, false);
  assert.equal(elements.submitButton.disabled, true);
  assert.equal(elements.createdTrackingBox.focused, true);

  for (const [id, value] of Object.entries(validReport)) {
    elements[id].value = value;
  }
  await elements.reportForm.fire("input");
  assert.equal(elements.submitButton.disabled, true);
  assert.match(elements.submitHelp.textContent, /Save or confirm/);

  const unloadEvent = {
    prevented: false,
    returnValue: null,
    preventDefault() {
      this.prevented = true;
    },
  };
  for (const handler of windowListeners.get("beforeunload") || []) {
    handler(unloadEvent);
  }
  assert.equal(unloadEvent.prevented, true);
  assert.equal(unloadEvent.returnValue, "");

  await elements.copyTrackingReferenceButton.fire("click");
  assert.equal(copiedText, trackingReference);
  assert.equal(elements.trackingReferenceSaved.checked, true);
  assert.equal(elements.submitButton.disabled, false);

  elements.trackingReferenceSaved.checked = false;
  await elements.trackingReferenceSaved.fire("change");
  assert.equal(elements.submitButton.disabled, true);

  await elements.downloadTrackingReferenceButton.fire("click");
  assert.equal(elements.trackingReferenceSaved.checked, true);
  assert.equal(lastDownloadLink.clicked, true);
  assert.equal(lastDownloadLink.download, "school-report-reference-01234567.txt");
  assert.equal(elements.submitButton.disabled, false);

  console.log("app/static/student.html: Iteration 4 behaviour PASS");
}


async function checkTeacherAccessBehaviour() {
  const ids = [
    "teacherAccessPanel",
    "teacherAccessForm",
    "teacherKeyInput",
    "teacherAccessButton",
    "teacherAccessError",
    "dashboardShell",
    "dashboardMessage",
    "reportList",
    "detailPanel",
    "refreshButton",
    "searchReports",
    "statusFilter",
    "sortOrder",
    "pendingCount",
    "repairCount",
    "resolvedCount",
  ];
  const elements = Object.fromEntries(ids.map((id) => [id, createFakeElement(id)]));
  elements.teacherAccessError.hidden = true;
  elements.dashboardShell.hidden = true;
  elements.dashboardMessage.hidden = true;
  elements.statusFilter.value = "All";
  elements.sortOrder.value = "newest";
  elements.searchReports.value = "";
  elements.refreshButton.innerHTML = '<span aria-hidden="true">&#8635;</span> Refresh';

  const documentStub = {
    title: "Teacher Dashboard",
    getElementById(id) {
      return elements[id];
    },
    createElement(tagName) {
      return createFakeElement(tagName);
    },
  };
  const replacedUrls = [];
  const windowStub = {
    location: {
      href: "http://127.0.0.1:8000/teacher",
    },
    history: {
      replaceState(_state, _title, url) {
        replacedUrls.push(url);
      },
    },
    confirm() {
      return false;
    },
  };

  const requestedCalls = [];
  const sampleReports = [
    {
      id: 102,
      studentName: "Alex Example",
      location: "Y Block",
      issueType: "Water leak",
      priority: "High",
      status: "Pending",
      description: "Water beside the sink.",
      createdAt: "30/08/2026, 08:00 PM",
      photoUrl: "",
    },
    {
      id: 101,
      studentName: "Jordan Example",
      location: "Gym",
      issueType: "Broken furniture",
      priority: "Medium",
      status: "Under Repair",
      description: "A bench is unstable.",
      createdAt: "30/08/2026, 07:00 PM",
      photoUrl: "",
    },
    {
      id: 100,
      studentName: "Legacy Fixture",
      location: "Legacy location",
      issueType: "Legacy issue",
      priority: "FAILER",
      status: "Pending",
      description: "Preserved legacy row.",
      createdAt: "Legacy fixture time",
      photoUrl: "",
    },
  ];
  async function fetchStub(url, options = {}) {
    requestedCalls.push({ url, options });
    const teacherKey = options.headers?.["X-Teacher-Key"];
    if (teacherKey === "wrong") {
      return {
        ok: false,
        status: 403,
        async json() {
          return { error: "Teacher access required." };
        },
      };
    }
    return {
      ok: true,
      status: 200,
      async json() {
        return sampleReports;
      },
    };
  }

  const runTeacherScript = new Function(
    "document",
    "window",
    "fetch",
    scripts.get("app/static/teacher.html"),
  );
  runTeacherScript(documentStub, windowStub, fetchStub);

  assert.equal(elements.teacherAccessPanel.hidden, false);
  assert.equal(elements.dashboardShell.hidden, true);
  assert.equal(elements.teacherKeyInput.focused, true);
  assert.equal(replacedUrls.length, 0);

  await elements.teacherAccessForm.fire("submit");
  assert.equal(requestedCalls.length, 0);
  assert.equal(elements.teacherAccessError.hidden, false);
  assert.equal(elements.teacherAccessError.textContent, "Enter the prototype teacher passcode.");

  elements.teacherKeyInput.value = "wrong";
  await elements.teacherKeyInput.fire("input");
  assert.equal(elements.teacherAccessError.hidden, true);
  await elements.teacherAccessForm.fire("submit");
  assert.equal(requestedCalls.at(-1).url, "/api/reports");
  assert.equal(requestedCalls.at(-1).options.headers["X-Teacher-Key"], "wrong");
  assert.doesNotMatch(requestedCalls.at(-1).url, /key=/);
  assert.equal(elements.teacherAccessError.hidden, false);
  assert.match(elements.teacherAccessError.textContent, /Passcode not accepted/);
  assert.equal(elements.dashboardShell.hidden, true);

  elements.teacherKeyInput.value = "teacher123";
  await elements.teacherAccessForm.fire("submit");
  assert.equal(requestedCalls.at(-1).url, "/api/reports");
  assert.equal(requestedCalls.at(-1).options.headers["X-Teacher-Key"], "teacher123");
  assert.equal(elements.teacherAccessPanel.hidden, true);
  assert.equal(elements.dashboardShell.hidden, false);
  assert.equal(elements.dashboardMessage.textContent, "Loaded 3 reports.");
  assert.equal(elements.teacherKeyInput.value, "");

  elements.sortOrder.value = "priority";
  await elements.sortOrder.fire("change");
  const priorityCards = elements.reportList.children.slice(-3);
  assert.match(priorityCards[0].children[0].innerHTML, /High/);
  assert.match(priorityCards[1].children[0].innerHTML, /Medium/);
  assert.match(priorityCards[2].children[0].innerHTML, /FAILER/);

  elements.searchReports.value = "water";
  await elements.searchReports.fire("input");
  const lastCard = elements.reportList.children.at(-1);
  assert.match(lastCard.children[0].innerHTML, /Water leak/);

  elements.searchReports.value = "failer";
  await elements.searchReports.fire("input");
  const legacyCard = elements.reportList.children.at(-1);
  assert.match(legacyCard.children[0].innerHTML, /priority-unknown/);

  elements.searchReports.value = "no matching report";
  await elements.searchReports.fire("input");
  assert.equal(elements.reportList.textContent, "No reports match this filter.");

  console.log("app/static/teacher.html: access retry behaviour PASS");
}


await checkStudentIteration4Behaviour();
await checkTeacherAccessBehaviour();
