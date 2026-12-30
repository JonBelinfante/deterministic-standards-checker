// java-kind: library

package com.example;

import java.io.PrintStream;
import java.text.MessageFormat;

public class OtherFormatCalls {
    public String run(PrintStream out, Formatter formatter, String name) {
        out.printf("user " + name);
        formatter.format("user " + name);
        Other.format("user " + name);
        format("user " + name);
        String joined = String.join(",", "user " + name);
        return MessageFormat.format("user " + name, joined);
    }

    private String format(String text) {
        return text;
    }

    private interface Formatter {
        String format(String text);
    }

    private static final class Other {
        static String format(String text) {
            return text;
        }
    }
}
