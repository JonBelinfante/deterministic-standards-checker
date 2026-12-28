// java-kind: library

package com.example;

public class DeclaredSystem {
    public void run(String text) {
        System.out.println(text);
    }

    private static final class System {
        private static final Out out = new Out();
    }

    private static final class Out {
        void println(String text) {
        }
    }
}
