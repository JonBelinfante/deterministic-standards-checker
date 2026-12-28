// java-kind: library

package com.example;

import java.io.File;

public class NotImported {
    public Object[] run(File file) throws Exception {
        return new Object[] {new FileReader(file), new FileWriter(file)};
    }
}
