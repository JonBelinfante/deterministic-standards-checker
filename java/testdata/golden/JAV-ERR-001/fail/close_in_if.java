// java-kind: library

package com.example;

import java.io.Closeable;
import java.io.IOException;

public class CloseInIf {
    public void shut(Closeable resource) {
        try {
            if (resource != null) {
                resource.close();
            }
        } catch (IOException e) {
        }
    }
}
