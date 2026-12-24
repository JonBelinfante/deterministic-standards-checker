// java-kind: library

package com.example;

public class DeclaredHere {
    static class Runnable {
        void run() {
        }
    }

    Runnable make() {
        return new Runnable() {
            @Override
            void run() {
            }
        };
    }
}
