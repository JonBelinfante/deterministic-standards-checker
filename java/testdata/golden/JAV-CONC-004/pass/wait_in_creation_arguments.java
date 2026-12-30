// java-kind: library

package com.example;

public class WaitInCreationArguments {
    private boolean c;

    int wait(long t) {
        return 0;
    }

    void run() {
        while (c) {
            new Foo(wait(5)) {
                void m() {
                }
            };
        }
    }
}
