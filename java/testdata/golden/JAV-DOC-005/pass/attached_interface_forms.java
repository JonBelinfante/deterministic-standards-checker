// java-kind: library

package com.example;

/** Holder. */
public interface AttachedInterfaceForms {
    /** The limit. */
    int LIMIT = 5;

    /** Runs. */
    void run();

    /** A point. */
    record Point(int x, int y) {
    }

    /** A marker. */
    @interface Marker {
        /** The value. */
        String value();
    }
}
