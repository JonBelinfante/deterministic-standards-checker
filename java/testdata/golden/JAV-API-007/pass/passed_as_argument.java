// java-kind: library

package com.example;

import java.io.PrintStream;
import java.io.PrintWriter;

public class PassedAsArgument {
    public PrintWriter wrap() {
        return new PrintWriter(System.out, true);
    }

    public PrintStream copy() {
        return new PrintStream(System.err);
    }
}
