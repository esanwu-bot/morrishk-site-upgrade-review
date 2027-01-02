using System;
using System.IO;
using System.Threading;
class Program {
    static volatile bool stop = false;
    static int Main(string[] args) {
        Console.CancelKeyPress += (s, e) => { e.Cancel = true; stop = true; };
        string marker = args.Length > 0 ? args[0] : "";
        if (marker != "") File.WriteAllText(marker + ".started", "started");
        for (int i = 0; i < 600 && !stop; i++) Thread.Sleep(100);
        if (stop && marker != "") File.WriteAllText(marker + ".graceful", "graceful");
        return 0;
    }
}
