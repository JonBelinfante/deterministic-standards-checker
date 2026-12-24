// java-kind: library

package com.example;

public class DeclaredRuntime {
    public void run(Runtime runtime) {
        Runtime.getRuntime().exec("ls");
        runtime.exec("pwd");
    }

    private static class Runtime {
        static Runtime getRuntime() {
            return null;
        }

        void exec(String command) {
        }
    }
}
