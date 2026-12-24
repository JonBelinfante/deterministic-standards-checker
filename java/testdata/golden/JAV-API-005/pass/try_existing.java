// java-kind: library

package com.example;

public class TryExisting {
    public void run(Shell existing, String c) throws Exception {
        try (existing) {
            existing.exec(c);
        }
    }
}
