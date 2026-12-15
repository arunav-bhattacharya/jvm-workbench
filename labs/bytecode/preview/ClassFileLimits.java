// JDK 24 or later. From labs/, after the demo StackDemo of the lesson on bytecode:
//   java bytecode/preview/ClassFileLimits.java
// Two facts of the ClassFile API: a copy with no change is not the same bytes, and a damaged method is found late.

import java.lang.classfile.ClassFile;
import java.lang.classfile.ClassModel;
import java.lang.classfile.ClassTransform;
import java.lang.classfile.MethodModel;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;

public class ClassFileLimits {
    public static void main(String[] args) throws Exception {
        ClassFile cf = ClassFile.of();
        byte[] bytes = Files.readAllBytes(Path.of("bytecode/build/classes/java/demo/workbench/bytecode/l02/StackDemo.class"));

        // 1. a transform that keeps every element
        byte[] copy = cf.transformClass(cf.parse(bytes), ClassTransform.ACCEPT_ALL);
        System.out.println("copy: " + bytes.length + " and " + copy.length + " bytes, the same bytes: " + Arrays.equals(bytes, copy));

        // 2. i2l, lmul in seconds: replace lmul (0x69) with 0xd0, a number that is no instruction
        for (int i = 1; i < bytes.length; i++) {
            if (bytes[i - 1] == (byte) 0x85 && bytes[i] == 0x69) bytes[i] = (byte) 0xd0;
        }
        ClassModel damaged = cf.parse(bytes);
        System.out.println("parse: no error, " + damaged.methods().size() + " methods");
        for (MethodModel m : damaged.methods()) {
            try {
                System.out.println("  " + m.methodName().stringValue() + ": " + m.code().orElseThrow().elementStream().count() + " elements");
            } catch (IllegalArgumentException e) {
                System.out.println("  " + m.methodName().stringValue() + ": " + e.getMessage());
            }
        }
    }
}
