// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class CloseOnlyTryWithResources {
    public void shut(String name) throws IOException {
        try (FileReader reader = new FileReader(name)) {
            reader.close();
        } catch (IOException e) {
        }
    }
}
