using System;
using System.IO;
using System.Threading;
class Program {
    static int Main(string[] args) {
        Console.CancelKeyPress += (s, e) => { e.Cancel = true; };
        string marker = args.Length > 0 ? args[0] : "";
        if (marker != "") File.WriteAllText(marker + ".started", "started");
        Thread.Sleep(60000);
        return 0;
    }
}
