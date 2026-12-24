// java-kind: library

package com.example;

public class IfaceRunnable {
    Runnable make() {
        return new Runnable() {
            @Override
            public void run() {
            }
        };
    }
}
