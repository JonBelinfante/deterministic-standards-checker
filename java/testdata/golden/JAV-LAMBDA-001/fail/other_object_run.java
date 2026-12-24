// java-kind: library

package com.example;

public class OtherObjectRun {
    private Runnable delegate;

    Runnable make() {
        return new Runnable() {
            @Override
            public void run() {
                delegate.run();
            }
        };
    }
}
