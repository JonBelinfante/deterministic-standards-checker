// java-kind: library

package com.example;

public class AnonymousPublicThrowable {
    public Object create() {
        return new Object() {
            public void run() throws Throwable {
            }

            protected void stop() throws Throwable {
            }
        };
    }
}
