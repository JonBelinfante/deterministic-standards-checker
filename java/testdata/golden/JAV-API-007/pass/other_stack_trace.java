// java-kind: library

package com.example;

import java.io.PrintWriter;

public class OtherStackTrace {
    public void run(Exception error, PrintWriter writer) {
        error.printStackTrace();
        error.printStackTrace(writer);
        error.printStackTrace(new PrintWriter(System.out));
    }
}
