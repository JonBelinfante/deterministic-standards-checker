// java-kind: library

package com.example;

import java.io.PrintStream;

public class SetOut {
    public void run(PrintStream destination) {
        System.setOut(destination);
        System.setErr(destination);
    }
}
