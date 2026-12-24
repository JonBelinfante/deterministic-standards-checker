// java-kind: library

package com.example;

public class AnonymousClassInConstant {
    static final Runnable TASK = new Runnable() {
        public void run() {
            use(7);
        }
    };

    static void use(int value) {
    }
}
