// java-kind: library

package com.example;

public class DeclaredRuntime {
    public void run() {
        Runtime.getRuntime().exit(1);
        Runtime.getRuntime().halt(2);
    }

    private static class Runtime {
        static Runtime getRuntime() {
            return null;
        }

        void exit(int code) {
        }

        void halt(int code) {
        }
    }
}
