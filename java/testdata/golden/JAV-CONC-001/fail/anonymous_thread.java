// java-kind: library

package com.example;

public class AnonymousThread {
    public void run() {
        new Thread() {
            @Override
            public void run() {
            }
        }.start();
    }
}
