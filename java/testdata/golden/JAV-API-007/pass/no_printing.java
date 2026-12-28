// java-kind: library

package com.example;

import java.io.PrintStream;

public class NoPrinting {
    public void run(PrintStream destination, String text) {
        destination.println(text);
    }
}
