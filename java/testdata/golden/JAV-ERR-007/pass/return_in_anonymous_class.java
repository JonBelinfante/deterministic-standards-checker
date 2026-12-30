// java-kind: library

package com.example;

public class ReturnInAnonymousClass {
    public Runnable run() {
        Runnable task = null;
        try {
            work();
        } finally {
            task = new Runnable() {
                @Override
                public void run() {
                    return;
                }
            };
        }
        return task;
    }

    private void work() {
    }
}
