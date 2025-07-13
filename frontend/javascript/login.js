// Citations 1
function getTimeOfDayGreeting() {

    /*
    
    Returns a greeting to the user
    based on the time of day.
    
    */

    let today = new Date();
    
    if ((today.getHours() >= 16 && today.getHours() < 24) || today.getHours() == 0) {

        return "evening";
    }

    else if (today.getHours() >= 1 && today.getHours() <= 10) {

        return "morning"
    }

    else {

        return "afternoon"
    }

}


// Greet user based on the time.
let userGreetingElement = document.getElementById("userGreeting");
userGreetingElement.textContent = `Good ${getTimeOfDayGreeting()}, please login...`;