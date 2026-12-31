// java-kind: library

package com.example;

public class NestedLogger2Holder {
    private static final class ConsoleLogger {
        void log(String text) {
            System.out.println(text);
        }
    }
}
