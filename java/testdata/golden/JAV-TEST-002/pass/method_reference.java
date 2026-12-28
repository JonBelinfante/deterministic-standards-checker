// java-kind: test

package com.example;

public class MethodReferenceTest {
    interface Napper {
        void nap(long millis) throws InterruptedException;
    }

    private final Napper napper = Thread::sleep;
}
