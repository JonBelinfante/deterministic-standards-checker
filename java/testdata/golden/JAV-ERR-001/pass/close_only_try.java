// java-kind: library

package com.example;

import java.io.Closeable;
import java.io.IOException;

public class CloseOnlyTry {
    public void shut(Closeable resource) {
        try {
            resource.close();
        } catch (IOException e) {
        }
    }
}
