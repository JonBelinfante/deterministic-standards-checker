// java-kind: library

package com.example;

public class QualifiedInnerCreation {
    private Holder holder;

    Runnable make() {
        return holder.new Runnable() {
            @Override
            public void run() {
                work();
            }
        };
    }

    void work() {
    }

    static class Holder {
    }
}
