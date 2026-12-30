// java-kind: library

package com.example;

/** Holder. */
public class LocalClassMember {
    /** Runs the job. */
    public void run() {
        class Local {
            public void go() {
            }
        }
        Runnable task = new Runnable() {
            public void run() {
            }
        };
    }
}
