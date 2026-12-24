// java-kind: library

package com.example;

import java.lang.ref.Cleaner;

public class CloseableResource implements AutoCloseable {
    private static final Cleaner CLEANER = Cleaner.create();

    @Override
    public void close() {
    }
}
