// java-kind: library

package com.example;

import java.io.IOException;

public class CatchParameterE {
    void close(AutoCloseable resource) {
        try {
            resource.close();
        } catch (IOException | RuntimeException e) {
            throw new IllegalStateException(e);
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }
}
