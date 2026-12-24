// java-kind: library

package com.example;

public class DeclaredDateCall {
    public void run(String s) {
        Date.valueOf(s);
    }

    private static class Date {
        static void valueOf(String text) {
        }
    }
}
