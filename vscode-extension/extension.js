// إضافة لغة عرب لـ VS Code — تشغيل، فحص أخطاء، إكمال تلقائي عربي
const vscode = require('vscode');
const { execFile } = require('child_process');
const path = require('path');

const KEYWORDS = ['اطبع','اسأل','إذا','كان','وإلا','طالما','لكل','في','دالة','أرجع',
  'صنف','استورد','من','صحيح','خطأ','فارغ','توقف','تابع','حاول','التقط','و','أو','ليس','أس',
  'اجعل','كرر','مرات','باسم','مكتبة','طول','نوع','مدى','قائمة','نص','عدد','فرز'];
const LIBS = ['الرياضيات','الملفات','قواعد_البيانات','الواجهات','الشبكات','النصوص','الزمن','العشوائية',
  'مكتبة_المصفوفات','مكتبة_البيانات','مكتبة_الرسوم','مكتبة_الصور','مكتبة_التعلم'];

function findRunner() {
  const cfg = vscode.workspace.getConfiguration('arab');
  const exe = cfg.get('executablePath');
  if (exe) return { cmd: exe, shell: true };
  const engine = cfg.get('enginePath');
  if (engine) return { cmd: (cfg.get('pythonPath') || 'python3') + ' "' + engine + '"', shell: true };
  return { cmd: 'عرب', shell: true };
}

function activate(context) {
  const diagnostics = vscode.languages.createDiagnosticCollection('arab');
  context.subscriptions.push(diagnostics);

  const run = () => {
    const editor = vscode.window.activeTextEditor;
    if (!editor) return;
    const file = editor.document.fileName;
    if (!file.endsWith('.arab')) {
      vscode.window.showErrorMessage('الملف الحالي ليس بامتداد .arab');
      return;
    }
    editor.document.save();
    const runner = findRunner();
    const term = vscode.window.createTerminal('عرب ▶');
    term.show();
    term.sendText(runner.cmd + ' شغل "' + file + '"');
  };

  const check = () => {
    const editor = vscode.window.activeTextEditor;
    if (!editor || !editor.document.fileName.endsWith('.arab')) return;
    const file = editor.document.fileName;
    const runner = findRunner();
    const command = runner.cmd + ' افحص "' + file + '"';
    require('child_process').exec(command, { encoding: 'utf-8' }, (err, stdout) => {
      diagnostics.delete(editor.document.uri);
      try {
        const result = JSON.parse(stdout);
        const items = (result.أخطاء || []).map(e => {
          const line = Math.max(0, (e.سطر || 1) - 1);
          return new vscode.Diagnostic(new vscode.Range(line, 0, line, 300), e.رسالة, vscode.DiagnosticSeverity.Error);
        });
        diagnostics.set(editor.document.uri, items);
      } catch (e) { /* تجاهل */ }
    });
  };

  context.subscriptions.push(
    vscode.commands.registerCommand('arab.run', run),
    vscode.commands.registerCommand('arab.check', check),
    vscode.workspace.onDidSaveTextDocument(d => { if (d.fileName.endsWith('.arab')) check(); }),
    vscode.window.onDidChangeActiveTextEditor(() => check()),
    vscode.languages.registerCompletionItemProvider('arab', {
      provideCompletionItems() {
        return [...KEYWORDS, ...LIBS].map(k => new vscode.CompletionItem(k, vscode.CompletionItemKind.Keyword));
      }
    })
  );
  check();
}
function deactivate() {}
module.exports = { activate, deactivate };
