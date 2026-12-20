package com.arena.arenapanel.shizuku;

import android.os.Binder;
import android.os.IBinder;
import android.os.Parcel;
import android.os.RemoteException;
import android.util.Log;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

public final class ShizukuUserService extends Binder {

    private static final String DESCRIPTOR =
            "com.arena.arenapanel.shizuku.IShizukuService";
    private static final int TRANSACTION_LIST_APPS = IBinder.FIRST_CALL_TRANSACTION;
    private static final int TRANSACTION_STOP_APP =
            IBinder.FIRST_CALL_TRANSACTION + 1;
    private static final int TRANSACTION_ROTATE_SCREEN =
            IBinder.FIRST_CALL_TRANSACTION + 2;
    private static final int TRANSACTION_RESTORE_ROTATION =
            IBinder.FIRST_CALL_TRANSACTION + 3;
    private static final int TRANSACTION_DESTROY = 16777115;
    private static final Pattern PACKAGE_NAME =
            Pattern.compile("[A-Za-z0-9_]+(?:\\.[A-Za-z0-9_]+)+");
    private String originalAutoRotation;
    private String originalUserRotation;

    public ShizukuUserService() {
        attachInterface(null, DESCRIPTOR);
    }

    @Override
    protected boolean onTransact(int code, Parcel data, Parcel reply, int flags)
            throws RemoteException {
        if (code == TRANSACTION_DESTROY) {
            try {
                restoreDeviceRotation();
            } catch (Exception error) {
                Log.e("ArenaPanelShizuku", "Unable to restore rotation", error);
            }
            System.exit(0);
            return true;
        }
        if (code == INTERFACE_TRANSACTION) {
            reply.writeString(DESCRIPTOR);
            return true;
        }

        data.enforceInterface(DESCRIPTOR);
        try {
            if (code == TRANSACTION_LIST_APPS) {
                String packages = listRunningThirdPartyPackages();
                reply.writeNoException();
                reply.writeString(packages);
                return true;
            }
            if (code == TRANSACTION_STOP_APP) {
                String packageName = data.readString();
                String ownPackageName = data.readString();
                String result = stopThirdPartyPackage(
                        packageName, ownPackageName
                );
                reply.writeNoException();
                reply.writeString(result);
                return true;
            }
            if (code == TRANSACTION_ROTATE_SCREEN) {
                int degrees = data.readInt();
                int direction = data.readInt();
                String orientation = rotateDeviceScreen(degrees, direction);
                reply.writeNoException();
                reply.writeString(orientation);
                return true;
            }
            if (code == TRANSACTION_RESTORE_ROTATION) {
                String result = restoreDeviceRotation();
                reply.writeNoException();
                reply.writeString(result);
                return true;
            }
        } catch (Exception error) {
            reply.writeException(error);
            return true;
        }
        return super.onTransact(code, data, reply, flags);
    }

    private static String listRunningThirdPartyPackages() throws IOException,
            InterruptedException {
        List<String> installedPackages = new ArrayList<>();
        String installed = runCommand(
                "/system/bin/pm", "list", "packages", "-3"
        );
        for (String line : installed.split("\\r?\\n")) {
            if (line.startsWith("package:")) {
                String packageName = line.substring("package:".length()).trim();
                if (PACKAGE_NAME.matcher(packageName).matches()) {
                    installedPackages.add(packageName);
                }
            }
        }

        List<String> runningPackages = new ArrayList<>();
        String processes = runCommand(
                "/system/bin/ps", "-A", "-o", "NAME"
        );
        for (String line : processes.split("\\r?\\n")) {
            String processName = line.trim();
            for (String packageName : installedPackages) {
                if (processName.equals(packageName)
                        || processName.startsWith(packageName + ":")) {
                    if (!runningPackages.contains(packageName)) {
                        runningPackages.add(packageName);
                    }
                    break;
                }
            }
        }

        StringBuilder result = new StringBuilder();
        for (String packageName : runningPackages) {
            if (result.length() > 0) {
                result.append('\n');
            }
            result.append(packageName);
        }
        return result.toString();
    }

    private static String stopThirdPartyPackage(
            String packageName, String ownPackageName)
            throws IOException, InterruptedException {
        if (packageName == null
                || !PACKAGE_NAME.matcher(packageName).matches()) {
            throw new IllegalArgumentException("Invalid package name");
        }
        if (packageName.equals(ownPackageName)) {
            throw new IllegalArgumentException(
                    "The panel cannot stop itself"
            );
        }

        List<String> packages = new ArrayList<>();
        for (String installed : listRunningThirdPartyPackages().split("\\r?\\n")) {
            if (!installed.isEmpty()) {
                packages.add(installed);
            }
        }
        if (!packages.contains(packageName)) {
            throw new IllegalArgumentException(
                    "Only installed third-party apps can be stopped"
            );
        }

        runCommand(
                "/system/bin/am", "force-stop", "--user", "current", packageName
        );
        return "Stopped " + packageName;
    }

    private String rotateDeviceScreen(int degrees, int direction)
            throws IOException, InterruptedException {
        if (degrees != 90 && degrees != 180 && degrees != 270) {
            throw new IllegalArgumentException("Invalid rotation angle");
        }
        if (direction != -1 && direction != 1) {
            throw new IllegalArgumentException("Invalid rotation direction");
        }
        if (originalAutoRotation == null || originalUserRotation == null) {
            String savedAutoRotation = runCommand(
                    "/system/bin/settings", "get", "system",
                    "accelerometer_rotation"
            ).trim();
            String savedUserRotation = runCommand(
                    "/system/bin/settings", "get", "system", "user_rotation"
            ).trim();
            if (!"0".equals(savedAutoRotation)
                    && !"1".equals(savedAutoRotation)) {
                throw new IllegalStateException(
                        "Could not read the previous auto-rotation setting"
                );
            }
            parseRotation(savedUserRotation);
            originalAutoRotation = savedAutoRotation;
            originalUserRotation = savedUserRotation;
        }
        String current = runCommand(
                "/system/bin/settings", "get", "system", "user_rotation"
        ).trim();
        int nextRotation = (parseRotation(current)
                + direction * (degrees / 90) + 4) % 4;
        try {
            runCommand(
                    "/system/bin/settings", "put", "system",
                    "accelerometer_rotation", "0"
            );
            runCommand(
                    "/system/bin/settings", "put", "system",
                    "user_rotation", Integer.toString(nextRotation)
            );
        } catch (IOException | InterruptedException error) {
            try {
                restoreDeviceRotation();
            } catch (IOException | InterruptedException restoreError) {
                error.addSuppressed(restoreError);
            }
            throw error;
        }
        return "Rotation set to " + (degrees * direction) + " degrees";
    }

    private static int parseRotation(String value) {
        try {
            int rotation = Integer.parseInt(value);
            if (rotation >= 0 && rotation <= 3) {
                return rotation;
            }
        } catch (NumberFormatException ignored) {
            // Report malformed Android settings values below.
        }
        throw new IllegalStateException(
                "Could not read the current screen rotation"
        );
    }

    private String restoreDeviceRotation()
            throws IOException, InterruptedException {
        if (originalAutoRotation == null || originalUserRotation == null) {
            return "Rotation settings unchanged";
        }
        runCommand(
                "/system/bin/settings", "put", "system",
                "user_rotation", originalUserRotation
        );
        runCommand(
                "/system/bin/settings", "put", "system",
                "accelerometer_rotation", originalAutoRotation
        );
        originalAutoRotation = null;
        originalUserRotation = null;
        return "Rotation settings restored";
    }

    private static String runCommand(String... command)
            throws IOException, InterruptedException {
        Process process = new ProcessBuilder(command)
                .redirectErrorStream(true)
                .start();
        StringBuilder output = new StringBuilder();
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(
                        process.getInputStream(), StandardCharsets.UTF_8
                )
        )) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (output.length() > 0) {
                    output.append('\n');
                }
                output.append(line);
            }
        }
        int exitCode = process.waitFor();
        if (exitCode != 0) {
            throw new IllegalStateException(
                    output.length() == 0
                            ? "Android command failed"
                            : output.toString()
            );
        }
        return output.toString();
    }
}
