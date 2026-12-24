// java-kind: library

package com.example;

import java.io.Closeable;
import java.io.IOException;

public class CloseOnlyTryTwoCatches {
    public void shut(Closeable resource) {
        try {
            resource.close();
        } catch (IOException e) {
        } catch (RuntimeException e) {
            // nothing to do
        }
    }
}
