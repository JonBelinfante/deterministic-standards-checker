// java-kind: library

package com.example;

public class DeclaredSystem {
    public void run() {
        System.exit(1);
    }

    private static class System {
        static void exit(int code) {
        }
    }
}
