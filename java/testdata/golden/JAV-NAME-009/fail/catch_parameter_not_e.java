// java-kind: library

package com.example;

public class CatchParameterNotE {
    void close(AutoCloseable resource) {
        try {
            resource.close();
        } catch (Exception x) {
            throw new IllegalStateException();
        }
    }
}
