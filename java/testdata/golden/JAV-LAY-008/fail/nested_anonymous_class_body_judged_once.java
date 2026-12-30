// java-kind: library

package com.example;

public class NestedAnonymousClassBodyJudgedOnce {
    void run() {
        Runnable task = new Runnable() {
            public void run() {
                first(); second();
            }
        };
    }
}
