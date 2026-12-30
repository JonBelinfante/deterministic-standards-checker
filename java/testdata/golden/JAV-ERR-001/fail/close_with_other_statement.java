// java-kind: library

package com.example;

import java.io.IOException;
import java.io.Writer;

public class CloseWithOtherStatement {
    public void shut(Writer writer) {
        try {
            writer.flush();
            writer.close();
        } catch (IOException e) {
        }
    }
}
