const robot = document.getElementById("robot");
const item = document.getElementById("item");

let robotX = 100;
let speed = 4;

let facing = 1;

let keys = {};

let grabbing = false;
let carrying = false;

robot.classList.add("idle");

document.addEventListener("keydown", (e) => {
    keys[e.code] = true;

    if (e.code === "Space" && !grabbing) {
        startGrab();
    }
});

document.addEventListener("keyup", (e) => {
    keys[e.code] = false;
});

function startGrab() {
    grabbing = true;

    robot.classList.remove("idle");
    robot.classList.remove("walking");
    robot.classList.remove("grabbing");

    void robot.offsetWidth;

    robot.classList.add("grabbing");
}

robot.addEventListener("animationend", (e) => {
    if (e.animationName === "grab") {
        grabbing = false;

        robot.classList.remove("grabbing");

        if (carrying) {
            dropItem();
        }
        else {
            if (checkPickup()) {
                pickItem();
            }
        }

        robot.classList.add("idle");
    }
});

function checkPickup() {
    const robotCenter = robotX + 32;
    const itemX = parseInt(item.style.left || 600);

    return Math.abs(robotCenter - itemX) < 90;
}

function pickItem() {
    carrying = true;
    item.classList.add("picked");
}

function dropItem() {
    carrying = false;
    item.classList.remove("picked");

    item.style.left = (robotX + 75 * facing) + "px";
    item.style.bottom = "145px";
}

function update() {
    let moving = false;

    if (!grabbing) {
        if (keys["ArrowRight"] || keys["KeyD"]) {
            robotX += speed;
            moving = true;
            facing = -1;
        }

        if (keys["ArrowLeft"] || keys["KeyA"]) {
            robotX -= speed;
            moving = true;
            facing = 1;
        }

        if (moving) {
            robot.classList.remove("idle");

            if (!robot.classList.contains("walking")) {
                robot.classList.add("walking");
            }
        }
        else {
            robot.classList.remove("walking");

            if (!robot.classList.contains("idle")) {
                robot.classList.add("idle");
            }
        }
    }

    robot.style.left = robotX + "px";
    robot.style.transform = `scale(2) scaleX(${facing})`;

    if (carrying) {
        item.style.left = (robotX - 75 * facing) + "px";
        item.style.bottom = "175px";
    }

    requestAnimationFrame(update);
}

update();