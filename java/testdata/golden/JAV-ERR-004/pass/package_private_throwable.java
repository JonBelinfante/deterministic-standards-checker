// java-kind: library

package com.example;

public class PackagePrivateThrowable {
    void run() throws Throwable {
    }

    abstract static class Base {
        abstract void run() throws Throwable;
    }

    enum Mode {
        FAST {
            void extra() throws Throwable {
            }
        };

        void run() throws Throwable {
        }
    }

    record Pair(int left, int right) {
        void run() throws Throwable {
        }
    }

    Object create() {
        return new Object() {
            void run() throws Throwable {
            }
        };
    }
}
