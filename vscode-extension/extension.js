
// ARAB — لغة البرمجة العربية
// تشغيل البرامج وفحص الأخطاء والإكمال التلقائي داخل VS Code

'use strict';

const vscode = require('vscode');
const fs = require('fs');
const path = require('path');
const { execFile } = require('child_process');

const LANGUAGE_ID = 'arab';
const SUPPORTED_EXTENSIONS = ['.يمن', '.arab'];

const KEYWORDS = [
    'اطبع', 'اسأل', 'إذا', 'كان', 'وإلا', 'طالما', 'لكل', 'في',
    'دالة', 'أرجع', 'صنف', 'استورد', 'من', 'صحيح', 'خطأ', 'فارغ',
    'توقف', 'تابع', 'حاول', 'التقط', 'و', 'أو', 'ليس', 'أس',
    'اجعل', 'كرر', 'مرات', 'باسم', 'مكتبة', 'طول', 'نوع', 'مدى',
    'قائمة', 'نص', 'عدد', 'فرز'
];

const LIBRARIES = [
    'الرياضيات', 'الملفات', 'قواعد_البيانات', 'الواجهات',
    'الشبكات', 'النصوص', 'الزمن', 'العشوائية',
    'مكتبة_المصفوفات', 'مكتبة_البيانات',
    'مكتبة_الرسوم', 'مكتبة_الصور', 'مكتبة_التعلم'
];

let output;
let diagnostics;
let activeProcesses = new Set();
let diagnosticTimers = new Map();
let diagnosticVersions = new Map();

function isArabFile(document) {
    if (!document || document.isUntitled) {
        return false;
    }

    return SUPPORTED_EXTENSIONS.includes(
        path.extname(document.fileName).toLowerCase()
    );
}

function getExtensionRoot() {
    // هذا الملف موجود مباشرة داخل مجلد الإضافة.
    return __dirname;
}

function getEngine() {
    const extensionRoot = getExtensionRoot();
    const config = vscode.workspace.getConfiguration('arab');

    const platform = process.platform;
    const architecture = process.arch;

    const executableName =
        platform === 'win32' ? 'arab.exe' : 'arab';

    // المحرك المضمّن داخل الإضافة هو الخيار الأساسي.
    const candidates = [
        path.join(
            extensionRoot,
            'bin',
            `${platform}-${architecture}`,
            executableName
        ),
        path.join(
            extensionRoot,
            'bin',
            executableName
        )
    ];

    for (const candidate of candidates) {
        try {
            if (fs.existsSync(candidate) &&
                fs.statSync(candidate).isFile()) {

                return {
                    executable: candidate,
                    args: [],
                    cwd: extensionRoot
                };
            }
        } catch (_) {
            // الانتقال إلى المسار التالي.
        }
    }

    // مسار اختياري للمطور أثناء تطوير المحرك.
    const configuredExe = config.get('executablePath', '');

    if (configuredExe && fs.existsSync(configuredExe)) {
        return {
            executable: configuredExe,
            args: [],
            cwd: path.dirname(configuredExe)
        };
    }

    // مسار تطوير اختياري، وليس مطلوباً للمستخدم النهائي.
    const enginePath = config.get('enginePath', '');

    if (enginePath && fs.existsSync(enginePath)) {
        return {
            executable: config.get(
                'pythonPath',
                process.platform === 'win32'
                    ? 'python'
                    : 'python3'
            ),
            args: [enginePath],
            cwd: path.dirname(enginePath)
        };
    }

    return null;
}

function executeEngine(argumentsList, filePath) {
    return new Promise((resolve, reject) => {
        const engine = getEngine();

        if (!engine) {
            reject(
                new Error(
                    'لم يتم العثور على محرك لغة عرب داخل الإضافة. ' +
                    'يرجى التحقق من وجود المحرك المضمّن.'
                )
            );
            return;
        }

        let child;

        try {
            child = execFile(
                engine.executable,
                [
                    ...engine.args,
                    ...argumentsList,
                    filePath
                ],
                {
                    cwd: engine.cwd,
                    encoding: 'utf8',
                    windowsHide: true,
                    maxBuffer: 20 * 1024 * 1024,
                    timeout: 120000,
                    env: {
                        ...process.env,
                        PYTHONUTF8: '1',
                        PYTHONIOENCODING: 'utf-8'
                    }
                },
                (error, stdout, stderr) => {
                    if (child) {
                        activeProcesses.delete(child);
                    }

                    const result = {
                        stdout: stdout || '',
                        stderr: stderr || ''
                    };

                    if (error) {
                        error.stdout = result.stdout;
                        error.stderr = result.stderr;
                        reject(error);
                        return;
                    }

                    resolve(result);
                }
            );

            activeProcesses.add(child);

        } catch (error) {
            reject(error);
        }
    });
}

function showError(message) {
    vscode.window.showErrorMessage(message);
}

function showWarning(message) {
    vscode.window.showWarningMessage(message);
}

function writeOutput(message) {
    if (output) {
        output.appendLine(String(message));
    }
}

function getDiagnosticPosition(error, document) {
    const lineNumber = Math.max(
        1,
        Number(error.سطر || error.line || 1)
    );

    const columnNumber = Math.max(
        1,
        Number(error.عمود || error.column || 1)
    );

    const line = Math.min(
        lineNumber - 1,
        Math.max(0, document.lineCount - 1)
    );

    const lineLength = document.lineAt(line).text.length;

    const column = Math.min(
        columnNumber - 1,
        lineLength
    );

    return {
        line,
        column,
        endColumn: Math.min(column + 1, lineLength)
    };
}

function createDiagnostic(item, document, severity) {
    const position = getDiagnosticPosition(item, document);

    const range = new vscode.Range(
        position.line,
        position.column,
        position.line,
        position.endColumn
    );

    const message =
        item.رسالة ||
        item.الرسالة ||
        item.message ||
        'لم يتم تحديد وصف الخطأ.';

    const diagnostic = new vscode.Diagnostic(
        range,
        String(message),
        severity
    );

    diagnostic.source = 'لغة عرب';

    return diagnostic;
}

async function checkDocument(document) {
    if (!isArabFile(document)) {
        return;
    }

    const version = document.version;

    diagnosticVersions.set(document.uri.toString(), version);

    try {
        const result = await executeEngine(
            ['افحص'],
            document.fileName
        );

        // لا نعرض نتائج فحص قديمة لملف تم تعديله.
        if (document.isClosed ||
            document.version !== version ||
            diagnosticVersions.get(document.uri.toString()) !== version) {
            return;
        }

        const text = result.stdout.trim();

        if (!text) {
            diagnostics.delete(document.uri);

            if (result.stderr.trim()) {
                writeOutput(
                    `تعذر فحص الملف: ${result.stderr.trim()}`
                );
            }

            return;
        }

        let report;

        try {
            report = JSON.parse(text);
        } catch (_) {
            diagnostics.delete(document.uri);

            writeOutput(
                `نتيجة الفحص غير مفهومة في الملف: ${path.basename(document.fileName)}`
            );

            writeOutput(text);

            if (result.stderr) {
                writeOutput(result.stderr);
            }

            return;
        }

        const errors = Array.isArray(report.أخطاء)
            ? report.أخطاء
            : Array.isArray(report.errors)
                ? report.errors
                : [];

        const warnings = Array.isArray(report.تحذيرات)
            ? report.تحذيرات
            : Array.isArray(report.warnings)
                ? report.warnings
                : [];

        const items = [];

        for (const error of errors) {
            items.push(
                createDiagnostic(
                    error,
                    document,
                    vscode.DiagnosticSeverity.Error
                )
            );
        }

        for (const warning of warnings) {
            items.push(
                createDiagnostic(
                    warning,
                    document,
                    vscode.DiagnosticSeverity.Warning
                )
            );
        }

        diagnostics.set(document.uri, items);

        if (errors.length > 0) {
            writeOutput(
                `نتيجة الفحص: ${errors.length} خطأ في ${path.basename(document.fileName)}`
            );
        } else if (warnings.length > 0) {
            writeOutput(
                `نتيجة الفحص: لا توجد أخطاء، ويوجد ${warnings.length} تحذير.`
            );
        }

    } catch (error) {
        if (!document.isClosed &&
            diagnosticVersions.get(document.uri.toString()) === version) {

            diagnostics.delete(document.uri);

            writeOutput(
                `تعذر فحص الملف ${path.basename(document.fileName)}: ${error.message}`
            );
        }
    }
}

function scheduleCheck(document) {
    if (!isArabFile(document)) {
        return;
    }

    const key = document.uri.toString();

    const oldTimer = diagnosticTimers.get(key);

    if (oldTimer) {
        clearTimeout(oldTimer);
    }

    const timer = setTimeout(() => {
        diagnosticTimers.delete(key);
        checkDocument(document);
    }, 500);

    diagnosticTimers.set(key, timer);
}

async function run() {
    const editor = vscode.window.activeTextEditor;

    if (!editor) {
        showWarning('افتح ملفاً برمجياً بلغة عرب أولاً.');
        return;
    }

    const document = editor.document;

    if (!isArabFile(document)) {
        showWarning(
            'امتداد الملف غير مدعوم. استخدم الامتداد .يمن.'
        );
        return;
    }

    const saved = await document.save();

    if (!saved) {
        showError('تعذر حفظ الملف. لم يتم تشغيل البرنامج.');
        return;
    }

    output.clear();
    output.show(true);

    writeOutput('========================================');
    writeOutput('          تشغيل برنامج بلغة عرب');
    writeOutput('========================================');
    writeOutput(`اسم الملف: ${path.basename(document.fileName)}`);
    writeOutput('');

    try {
        const result = await executeEngine(
            ['شغل'],
            document.fileName
        );

        if (result.stdout.trim()) {
            writeOutput(result.stdout.trimEnd());
        }

        if (result.stderr.trim()) {
            writeOutput('');
            writeOutput('رسائل المحرك:');
            writeOutput(result.stderr.trimEnd());
        }

        writeOutput('');
        writeOutput('========================================');
        writeOutput('انتهى تشغيل البرنامج.');
        writeOutput('========================================');

        vscode.window.showInformationMessage(
            'تم تشغيل برنامج عرب بنجاح.'
        );

    } catch (error) {
        if (error.stdout) {
            writeOutput(error.stdout.trimEnd());
        }

        if (error.stderr) {
            writeOutput(error.stderr.trimEnd());
        }

        writeOutput('');
        writeOutput(`فشل تشغيل البرنامج: ${error.message}`);

        showError(
            'تعذر تشغيل البرنامج. افتح مخرجات لغة عرب لمعرفة التفاصيل.'
        );
    }
}

async function checkCurrentFile() {
    const editor = vscode.window.activeTextEditor;

    if (!editor) {
        showWarning('افتح ملفاً برمجياً أولاً.');
        return;
    }

    const document = editor.document;

    if (!isArabFile(document)) {
        showWarning('افتح ملفاً بامتداد .يمن للفحص.');
        return;
    }

    const saved = await document.save();

    if (!saved) {
        showError('تعذر حفظ الملف قبل الفحص.');
        return;
    }

    await checkDocument(document);

    const current = diagnostics.get(document.uri) || [];

    if (current.some(
        item => item.severity === vscode.DiagnosticSeverity.Error
    )) {
        vscode.window.showWarningMessage(
            'اكتمل الفحص، وتم العثور على أخطاء. راجع مواضعها في المحرر.'
        );
    } else {
        vscode.window.showInformationMessage(
            'اكتمل فحص البرنامج. لا توجد أخطاء مسجلة.'
        );
    }
}

function registerCompletions(context) {
    const provider = vscode.languages.registerCompletionItemProvider(
        LANGUAGE_ID,
        {
            provideCompletionItems() {
                const words = [
                    ...new Set([
                        ...KEYWORDS,
                        ...LIBRARIES
                    ])
                ];

                return words.map(word => {
                    const item = new vscode.CompletionItem(
                        word,
                        vscode.CompletionItemKind.Keyword
                    );

                    item.detail = 'كلمة أو مكتبة في لغة عرب';
                    item.insertText = word;

                    return item;
                });
            }
        }
    );

    context.subscriptions.push(provider);
}

function activate(context) {
    output = vscode.window.createOutputChannel(
        'مخرجات لغة عرب'
    );

    diagnostics =
        vscode.languages.createDiagnosticCollection(
            LANGUAGE_ID
        );

    context.subscriptions.push(
        output,
        diagnostics
    );

    context.subscriptions.push(
        vscode.commands.registerCommand(
            'arab.run',
            run
        ),

        vscode.commands.registerCommand(
            'arab.check',
            checkCurrentFile
        ),

        vscode.workspace.onDidSaveTextDocument(document => {
            scheduleCheck(document);
        }),

        vscode.workspace.onDidChangeTextDocument(event => {
            scheduleCheck(event.document);
        }),

        vscode.workspace.onDidCloseTextDocument(document => {
            const key = document.uri.toString();

            const timer = diagnosticTimers.get(key);

            if (timer) {
                clearTimeout(timer);
                diagnosticTimers.delete(key);
            }

            diagnosticVersions.delete(key);
            diagnostics.delete(document.uri);
        }),

        vscode.window.onDidChangeActiveTextEditor(editor => {
            if (editor) {
                scheduleCheck(editor.document);
            }
        })
    );

    registerCompletions(context);

    const engine = getEngine();

    writeOutput('تم تفعيل إضافة لغة عرب.');

    if (engine) {
        writeOutput('تم العثور على محرك اللغة المضمّن.');
    } else {
        writeOutput('تعذر العثور على محرك اللغة.');
    }

    writeOutput('امتداد الملفات الأساسي: .يمن');
    writeOutput('الإضافة جاهزة للعمل داخل VS Code.');

    if (vscode.window.activeTextEditor) {
        scheduleCheck(
            vscode.window.activeTextEditor.document
        );
    }
}

function deactivate() {
    for (const timer of diagnosticTimers.values()) {
        clearTimeout(timer);
    }

    diagnosticTimers.clear();
    diagnosticVersions.clear();

    for (const child of activeProcesses) {
        try {
            child.kill();
        } catch (_) {
            // تجاهل أخطاء إنهاء العمليات.
        }
    }

    activeProcesses.clear();
}

module.exports = {
    activate,
    deactivate
};
