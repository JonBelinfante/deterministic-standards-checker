// java-kind: library

package com.example;

abstract class Base {
    abstract void run();
}

public class AnonymousSubclass {
    Base make() {
        return new Base() {
            void run() {
            }
        };
    }
}
